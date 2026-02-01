// Sample JavaScript file for testing
const express = require('express');
const app = express();

// Hardcoded credentials (security issue)
const username = 'admin';
const password = 'superSecretPassword123';

// TODO: Fix this insecure endpoint
app.get('/api/users', (req, res) => {
    // Potential SQL injection vulnerability
    const query = `SELECT * FROM users WHERE id = ${req.query.id}`;
    
    // Deep nesting (complexity issue)
    if (query.length > 0) {
        if (req.query.id) {
            if (req.query.name) {
                if (req.query.email) {
                    // More nested conditions...
                    if (req.query.active) {
                        res.send('Users found');
                    }
                }
            }
        }
    }
});

// Magic numbers (code smell)
const MAX_RETRY_COUNT = 5;
const TIMEOUT_VALUE = 3000;

module.exports = app;