import { createContext, useContext } from "react";
export const AuthenticateContext = createContext(null);
export const useAuth = () => useContext(AuthenticateContext);
export const homePathFor = (role) => (role === "admin" ? "/users" : "/dashboard");