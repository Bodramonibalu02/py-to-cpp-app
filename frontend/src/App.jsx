import React, { useState } from 'react';
import Editor from '@monaco-editor/react';
import axios from 'axios';

function App() {
  const [pythonCode, setPythonCode] = useState("print('Hello World')");
  const [cppCode, setCppCode] = useState("// C++ code will appear here");
  const [output, setOutput] = useState("");
  const [loading, setLoading] = useState(false);

  const handleRun = async () => {
    setLoading(true);
    try {
      const res = await axios.post('http://127.0.0.1:8000/run', { source_code: pythonCode });
      setOutput(res.data.output);
    } catch (err) {
      setOutput("Error connecting to Backend. Is main.py running?");
    }
    setLoading(false);
  };

  const handleConvert = async () => {
    try {
      const res = await axios.post('http://127.0.0.1:8000/convert', { source_code: pythonCode });
      setCppCode(res.data.cpp_code);
    } catch (err) {
      alert("Conversion failed. check Backend.");
    }
  };

  return (
    <div style={{ padding: '20px', backgroundColor: '#1e1e1e', color: 'white', minHeight: '100vh' }}>
      <h2 style={{ textAlign: 'center', marginBottom: '20px' }}>PyToCpp IDE</h2>

      <div style={{ display: 'flex', gap: '20px', height: '70vh' }}>

        {/* Python Section */}
        <div style={{ flex: 1, display: 'flex', flexDirection: 'column' }}>
          <h3>Python Input</h3>
          <Editor
            theme="vs-dark"
            defaultLanguage="python"
            value={pythonCode}
            onChange={(v) => setPythonCode(v)}
          />
          <button onClick={handleRun} style={btnStyle}>Run Python</button>
        </div>

        {/* C++ Section */}
        <div style={{ flex: 1, display: 'flex', flexDirection: 'column' }}>
          <h3>C++ Output</h3>
          <Editor
            theme="vs-dark"
            defaultLanguage="cpp"
            value={cppCode}
            options={{ readOnly: true }}
          />
          <button onClick={handleConvert} style={{ ...btnStyle, backgroundColor: '#ff9800' }}>Convert to C++</button>
        </div>

      </div>

      {/* Terminal Output */}
      <div style={{ marginTop: '20px', padding: '15px', backgroundColor: '#000', border: '1px solid #444', borderRadius: '5px' }}>
        <strong style={{ color: '#aaa' }}>Console:</strong>
        <pre style={{ color: '#0f0', marginTop: '10px' }}>{output}</pre>
      </div>
    </div>
  );
}

const btnStyle = {
  padding: '10px', marginTop: '10px', cursor: 'pointer', border: 'none',
  borderRadius: '4px', backgroundColor: '#4caf50', color: 'white', fontWeight: 'bold'
};

export default App;
