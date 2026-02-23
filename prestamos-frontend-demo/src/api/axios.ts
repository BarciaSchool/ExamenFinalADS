import axios, {
  AxiosInstance,
  AxiosError,
  InternalAxiosRequestConfig,
} from 'axios';
import { getSelectedFideicomiso } from '../utils/fideicomiso-storage';

/** ---------- CONSTANTS ---------- */
const BASE_URL = 'http://localhost:8000/api';
const ACCESS_TOKEN_KEY = 'access_token';
const REFRESH_TOKEN_KEY = 'refresh_token';
const refreshClient = axios.create({ baseURL: BASE_URL }); 

/** ---------- INTERFACES ---------- */
interface FailedRequest {
  resolve: (token: string) => void;
  reject: (error: any) => void;
}

/** ---------- AXIOS INSTANCE ---------- */
const api: AxiosInstance = axios.create({
  baseURL: BASE_URL,
  headers: { 'Content-Type': 'application/json' },
});

/** ---------- UTILS ---------- */
function forceLogout() {
  localStorage.removeItem(ACCESS_TOKEN_KEY);
  localStorage.removeItem(REFRESH_TOKEN_KEY);
  window.location.href = '/login';
}

function isTokenInvalid(error: AxiosError): boolean {
  const data = error.response?.data as any;
  return (
    error.response?.status === 401 &&
    data &&
    (
      data.code === 'token_not_valid' ||
      (typeof data.detail === 'string' &&
        (data.detail.includes('Token is expired') ||
          data.detail.includes('Given token not valid')))
    )
  );
}

function isRefreshUrl(url?: string) {
  return !!url && url.includes('token/refresh');
}

/** ---------- STATE FOR REFRESH FLOW ---------- */
let isRefreshing = false;
let failedQueue: FailedRequest[] = [];

function processQueue(error: any, token: string | null = null) {
  failedQueue.forEach(({ resolve, reject }) => {
    error ? reject(error) : resolve(token!);
  });
  failedQueue = [];
}

/** ---------- REQUEST INTERCEPTOR ---------- */
api.interceptors.request.use(
  (config: InternalAxiosRequestConfig) => {
    const token = localStorage.getItem(ACCESS_TOKEN_KEY);
    if (token) {
      config.headers = config.headers || {};
      config.headers.Authorization = `Bearer ${token}`;
    }

    if (config.method === 'get') {
      const selected = getSelectedFideicomiso();
      if (selected) {
        config.params = {
          ...config.params,
          fideicomiso: selected.toString(),
        };
      }
    }

    return config;
  },
  (error: any) => Promise.reject(error)
);

/** ---------- RESPONSE INTERCEPTOR ---------- */
api.interceptors.response.use(
  response => response,
  async (error: AxiosError) => {
    const originalRequest = error.config as InternalAxiosRequestConfig & { _retry?: boolean };

    const status = error.response?.status;
    const data = error.response?.data as any;
    const accessExpired =
      status === 401 &&
      data &&
      (
        data.code === 'token_not_valid' ||
        (typeof data.detail === 'string' &&
          (data.detail.includes('Token is expired') ||
            data.detail.includes('Given token not valid')))
      );

    const noRefresh =
      !status ||
      status !== 401 ||
      isRefreshUrl(originalRequest?.url) ||
      originalRequest?._retry === true;

    if (noRefresh) {
      if (status === 401) forceLogout();
      return Promise.reject(error);
    }

    const refreshToken = localStorage.getItem(REFRESH_TOKEN_KEY);
    if (!refreshToken || !accessExpired) {
      forceLogout();
      return Promise.reject(error);
    }

    originalRequest._retry = true;

    if (isRefreshing) {
      return new Promise<string>((resolve, reject) => {
        failedQueue.push({ resolve, reject });
      }).then((token) => {
        originalRequest.headers = originalRequest.headers || {};
        originalRequest.headers['Authorization'] = `Bearer ${token}`;
        return api(originalRequest);
      }).catch((err) => Promise.reject(err));
    }

    isRefreshing = true;

    try {
      const { data: r } = await refreshClient.post('token/refresh/', { refresh: refreshToken });
      const newToken = (r as any).access as string; 
      if (!newToken) throw new Error('No access token in refresh response');

      localStorage.setItem(ACCESS_TOKEN_KEY, newToken);
      api.defaults.headers.common['Authorization'] = `Bearer ${newToken}`;
      processQueue(null, newToken);

      originalRequest.headers = originalRequest.headers || {};
      originalRequest.headers['Authorization'] = `Bearer ${newToken}`;
      return api(originalRequest);

    } catch (err) {
      processQueue(err as any, null);
      forceLogout();
      return Promise.reject(err);
    } finally {
      isRefreshing = false;
    }
  }
);

/** ---------- EXPORT API INSTANCE ---------- */
export default api;
