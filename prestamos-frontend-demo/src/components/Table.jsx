import { useState, useMemo, useEffect } from "react";
import { Pencil, Trash2 } from "lucide-react";
import { TextInput, Pagination } from "flowbite-react";

function normalize(str) {
    return String(str)
        .normalize("NFD")
        .replace(/[\u0300-\u036f]/g, "")
        .toLowerCase();
}

const ReusableTable = ({ columns, data, onEdit, onDelete }) => {
  return (
    <div className="overflow-x-auto">
      <table className="table-hover table w-full rounded-md border">
        <thead className="bg-gray-100 dark:bg-gray-800">
          <tr>
            {columns.map((col) => (
              <th
                key={col.key}
                className="px-4 py-2 text-start text-xs font-semibold text-gray-700 dark:text-gray-300"
              >
                {col.label}
              </th>
            ))}
            {(onEdit || onDelete) && (
              <th className="px-4 py-2 text-start text-xs font-semibold text-gray-700 dark:text-gray-300">
                Acciones
              </th>
            )}
          </tr>
        </thead>
        <tbody>
          {(!data || data.length === 0) ? (
            <tr>
              <td colSpan={columns.length + (onEdit || onDelete ? 1 : 0)} className="text-xs text-center py-8 text-gray-400">
                Sin resultados
              </td>
            </tr>
          ) : (
            data.map((item, index) => (
              <tr key={item.id || index} className="text-xs border-b hover:bg-gray-50 dark:hover:bg-gray-700">
                {columns.map((col) => (
                  <td key={col.key} className="px-4 py-2">
                    {col.render ? col.render(item) : item[col.key]}
                  </td>
                ))}
                {(onEdit || onDelete) && (
                  <td className="px-4 py-2 text-center">
                    {/* tus botones */}
                  </td>
                )}
              </tr>
            ))
          )}
        </tbody>
      </table>
    </div>
  );
};

export default ReusableTable;
