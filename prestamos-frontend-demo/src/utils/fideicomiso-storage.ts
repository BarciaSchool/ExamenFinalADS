export const getSelectedFideicomiso = () => {
  const stored = localStorage.getItem("selectedFideicomiso");
  return stored ? Number(stored) : null;
};
