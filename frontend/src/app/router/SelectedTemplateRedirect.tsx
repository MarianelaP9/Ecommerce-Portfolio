import { Navigate } from 'react-router-dom';

export function SelectedTemplateRedirect() {
  return <Navigate to="/" replace />;
}
