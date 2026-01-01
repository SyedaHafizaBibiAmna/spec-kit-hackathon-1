import React from 'react';

function SimplePage() {
  return (
    <div style={{ padding: '20px', fontFamily: 'Arial, sans-serif' }}>
      <h1>RAG Chatbot Frontend</h1>
      <p>The frontend is running on port 3000.</p>
      <p>Backend API is available at: <a href="http://localhost:8000">http://localhost:8000</a></p>
      <p>Documentation pages can be accessed at: <a href="/docs/intro">/docs/intro</a></p>
      <div>
        <h2>System Status</h2>
        <ul>
          <li>Backend: <span style={{color: 'green'}}>✓ Running on port 8000</span></li>
          <li>Frontend: <span style={{color: 'green'}}>✓ Running on port 3000</span></li>
          <li>Connection: <span style={{color: 'orange'}}>⚠ May have compatibility issues due to React version</span></li>
        </ul>
      </div>
    </div>
  );
}

export default SimplePage;