// TypeScript helper functions
export interface User {
  id: number;
  name: string;
  email: string;
  permissions?: string[];
}

// Function that might be too complex
export function processUserData(users: User[], filter: string, sortBy: string, includeInactive: boolean, maxResults: number): User[] {
  let results = [...users];
  
  // Multiple nested conditions
  if (filter) {
    if (filter.includes('@')) {
      results = results.filter(user => user.email.includes(filter));
    } else {
      results = results.filter(user => user.name.includes(filter));
    }
  }
  
  if (!includeInactive) {
    if (results.length > 0) {
      results = results.filter(user => {
        if (user.permissions) {
          return user.permissions.includes('active');
        }
        return false;
      });
    }
  }
  
  // Sorting logic
  if (sortBy) {
    results.sort((a, b) => {
      if (sortBy === 'name') return a.name.localeCompare(b.name);
      if (sortBy === 'email') return a.email.localeCompare(b.email);
      if (sortBy === 'id') return a.id - b.id;
      return 0;
    });
  }
  
  return results.slice(0, maxResults);
}

// Function with magic numbers
export function calculateScore(points: number, multiplier: number = 1.5): number {
  const bonusThreshold = 100;
  const maxMultiplier = 5;
  
  if (points > bonusThreshold) {
    return points * Math.min(multiplier, maxMultiplier) + 50; // Magic number
  }
  
  return points * multiplier;
}