import React from "react";
import { Button } from "flowbite-react";
import { Download } from "lucide-react";

export default function DownloadCSVButton({ filename, onDownload }) {
    const handleDownload = async () => {
        try {
            const res = await onDownload();
            const url = window.URL.createObjectURL(new Blob([res.data]));
            const a = document.createElement("a");
            a.href = url;
            a.download = filename;
            a.click();
            window.URL.revokeObjectURL(url);
        } catch (err) {
            console.error("Error al descargar CSV", err);
        }
    };

    return (
        <Button
            onClick={handleDownload}
            color="gray"
            className="flex items-center gap-2"
        >
            <Download size={16} /> Descargar CSV
        </Button>
    );
}
