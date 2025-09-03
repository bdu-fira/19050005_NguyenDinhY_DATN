import React, { createContext, useState, useContext } from 'react';

const ApiContext = createContext();

export const ApiProvider = ({ children }) => {
  const [apiHost, setApiHost] = useState('http://localhost:8000');

  return (
    <ApiContext.Provider value={{ apiHost, setApiHost }}>
      {children}
    </ApiContext.Provider>
  );
};

export const useApi = () => useContext(ApiContext);
