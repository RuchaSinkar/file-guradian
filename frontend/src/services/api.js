
const API_BASE_URL = "http://127.0.0.1:8000/api";

export async function apiRequest(endpoint) {
  try {
    const response = await fetch(`${API_BASE_URL}${endpoint}`);

    if (!response.ok) {
      throw new Error(`API Error: ${response.status}`);
    }

    return await response.json();
  } catch (error) {
    console.error("File Guardian API:", error);
    throw error;
  }
}
export async function restoreFile(operationId) {
  const response = await fetch(
    `${API_BASE_URL}/files/${operationId}/restore`,
    { method: "POST" }
  );

  const data = await response.json();

  if (!response.ok) {
    throw new Error(data.detail || "Restoration failed");
  }

  return data;
}
export async function restoreBackup(operationId) {
  const response = await fetch(
    `${API_BASE_URL}/backups/${operationId}/restore`,
    { method: "POST" }
  );

  const data = await response.json();

  if (!response.ok) {
    throw new Error(data.detail || "Backup restoration failed");
  }

  return data;
}
export const getHealth = () => apiRequest("/health");
export const getOverview = () => apiRequest("/overview");
export const getFiles = (params = "") => apiRequest(`/files${params}`);
export const getHistory = () => apiRequest("/history");
export const getIntegrity = () => apiRequest("/integrity");
export const getBackups = () => apiRequest("/backups");
export const getStorage = () => apiRequest("/storage");
