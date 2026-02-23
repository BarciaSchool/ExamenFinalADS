import { Button, Tooltip } from "flowbite-react";
import { useNavigate } from "react-router-dom";
import { BookOpen, FileText, FileCode2 } from "lucide-react"; 

export default function ApiDocPage() {
    const navigate = useNavigate();

    const handleGoTo = (path) => {
        navigate(path);
    };

    return (
        <div className="max-w-xl mx-auto mt-8 p-6 rounded-2xl shadow bg-white dark:bg-gray-900">
            <h1 className="text-2xl font-bold mb-2 text-gray-800 dark:text-white">
                Documentación de la API
            </h1>
            <p className="mb-6 text-gray-600 dark:text-gray-400">
                Accede a la documentación técnica de la API en diferentes formatos.
            </p>
            <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                <Tooltip content="Swagger UI interactivo">
                    <Button
                        color="info"
                        className="w-full flex items-center gap-2"
                        onClick={() => handleGoTo("/api/swagger")}
                    >
                        <BookOpen size={18} /> Swagger UI
                    </Button>
                </Tooltip>
                <Tooltip content="Redoc, documentación estructurada">
                    <Button
                        color="purple"
                        className="w-full flex items-center gap-2"
                        onClick={() => handleGoTo("/api/redoc")}
                    >
                        <FileText size={18} /> ReDoc
                    </Button>
                </Tooltip>
                <Tooltip content="Descargar esquema OpenAPI JSON">
                    <Button
                        color="gray"
                        className="w-full flex items-center gap-2"
                        onClick={() => handleGoTo("/api/swagger.json")}
                    >
                        <FileCode2 size={18} /> Swagger JSON
                    </Button>
                </Tooltip>
            </div>
        </div>
    );
}
