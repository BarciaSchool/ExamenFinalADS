import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";
import path from "path";
import flowbiteReact from "flowbite-react/plugin/vite";

export default defineConfig({
    plugins: [react(), flowbiteReact()],
    server: {
        host: "0.0.0.0",
        port: 3000,
        allowedHosts: ['ec2-18-205-190-136.compute-1.amazonaws.com', 'prestamos.asesoriasmurillo.com', 'localhost'],    
    },
    resolve: {
        alias: {
            "@": path.resolve(__dirname, "./src"),
            "@components": path.resolve(__dirname, "./src/components"),
            "@api": path.resolve(__dirname, "./src/api"),
            "@hooks": path.resolve(__dirname, "./src/hooks"),
            "@utils": path.resolve(__dirname, "./src/utils"),
            "@contexts": path.resolve(__dirname, "./src/contexts"),
            "@routes": path.resolve(__dirname, "./src/routes"),
            "@assets": path.resolve(__dirname, "./src/assets"),
            "@styles": path.resolve(__dirname, "./src/styles"),

        },
    },
});