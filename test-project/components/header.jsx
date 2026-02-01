import React, { useState, useEffect } from 'react';

// Component with potential issues
const Header = ({ title, user }) => {
  const [isVisible, setIsVisible] = useState(true);
  
  // Complex conditional rendering
  useEffect(() => {
    if (user && user.permissions) {
      if (user.permissions.admin) {
        if (user.permissions.superUser) {
          if (user.permissions.canAccess) {
            console.log('Admin user logged in'); // Debug leftover
          }
        }
      }
    }
  }, [user]);

  return (
    <header className="header">
      <h1>{title}</h1>
      {isVisible && (
        <nav>
          {/* Some navigation elements */}
        </nav>
      )}
    </header>
  );
};

export default Header;