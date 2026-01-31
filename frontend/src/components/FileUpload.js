import React, { useRef, useState, useEffect } from 'react';
import './FileUpload.css';

function FileUpload({ onUpload, loading }) {
  console.log('[FileUpload] Component rendered, loading:', loading);
  
  const fileInputRef = useRef(null);
  const [dragActive, setDragActive] = useState(false);
  const [selectedFile, setSelectedFile] = useState(null);

  useEffect(() => {
    if (selectedFile) {
      console.log('[FileUpload] File selected:', {
        name: selectedFile.name,
        size: selectedFile.size,
        type: selectedFile.type,
        sizeMB: (selectedFile.size / 1024 / 1024).toFixed(2)
      });
    }
  }, [selectedFile]);

  const handleDrag = (e) => {
    e.preventDefault();
    e.stopPropagation();
    if (e.type === 'dragenter' || e.type === 'dragover') {
      if (!dragActive) {
        console.log('[FileUpload] Drag entered/over - activating drag state');
        setDragActive(true);
      }
    } else if (e.type === 'dragleave') {
      console.log('[FileUpload] Drag left - deactivating drag state');
      setDragActive(false);
    }
  };

  const handleDrop = (e) => {
    console.log('[FileUpload] ========================================');
    console.log('[FileUpload] File dropped via drag & drop');
    e.preventDefault();
    e.stopPropagation();
    setDragActive(false);
    console.log('[FileUpload] Drag state deactivated');

    if (e.dataTransfer.files && e.dataTransfer.files[0]) {
      const file = e.dataTransfer.files[0];
      console.log('[FileUpload] Dropped file detected:', file.name);
      if (validateFile(file)) {
        console.log('[FileUpload] ✓ File validation passed');
        setSelectedFile(file);
      } else {
        console.log('[FileUpload] ✗ File validation failed');
      }
    } else {
      console.log('[FileUpload] ✗ No file found in drop event');
    }
    console.log('[FileUpload] ========================================');
  };

  const handleFileSelect = (e) => {
    console.log('[FileUpload] ========================================');
    console.log('[FileUpload] File selected via file input');
    if (e.target.files && e.target.files[0]) {
      const file = e.target.files[0];
      console.log('[FileUpload] Selected file:', file.name);
      if (validateFile(file)) {
        console.log('[FileUpload] ✓ File validation passed');
        setSelectedFile(file);
      } else {
        console.log('[FileUpload] ✗ File validation failed');
      }
    } else {
      console.log('[FileUpload] ✗ No file selected');
    }
    console.log('[FileUpload] ========================================');
  };

  const validateFile = (file) => {
    console.log('[FileUpload] Validating file:', file.name);
    const validTypes = ['.pdf', '.txt'];
    const fileExtension = '.' + file.name.split('.').pop().toLowerCase();
    console.log('[FileUpload] File extension:', fileExtension);
    
    if (!validTypes.includes(fileExtension)) {
      console.log('[FileUpload] ✗ Invalid file type:', fileExtension);
      alert('Please upload a PDF or TXT file');
      return false;
    }
    console.log('[FileUpload] ✓ File type is valid');
    
    const maxSize = 50 * 1024 * 1024; // 50MB
    console.log('[FileUpload] File size:', file.size, 'bytes (', (file.size / 1024 / 1024).toFixed(2), 'MB)');
    console.log('[FileUpload] Max allowed size:', maxSize, 'bytes (50 MB)');
    
    if (file.size > maxSize) {
      console.log('[FileUpload] ✗ File too large');
      alert('File size must be less than 50MB');
      return false;
    }
    console.log('[FileUpload] ✓ File size is within limits');
    
    return true;
  };

  const handleSubmit = () => {
    console.log('[FileUpload] ========================================');
    console.log('[FileUpload] Submit button clicked');
    if (selectedFile) {
      console.log('[FileUpload] Calling onUpload with file:', selectedFile.name);
      onUpload(selectedFile);
    } else {
      console.log('[FileUpload] ✗ No file selected, cannot submit');
    }
    console.log('[FileUpload] ========================================');
  };

  const handleReset = () => {
    console.log('[FileUpload] Reset button clicked - clearing selected file');
    setSelectedFile(null);
    if (fileInputRef.current) {
      fileInputRef.current.value = '';
      console.log('[FileUpload] ✓ File input cleared');
    }
  };

  return (
    <div className="file-upload-container">
      <div
        className={`drop-zone ${dragActive ? 'drag-active' : ''} ${selectedFile ? 'has-file' : ''}`}
        onDragEnter={handleDrag}
        onDragLeave={handleDrag}
        onDragOver={handleDrag}
        onDrop={handleDrop}
        onClick={() => fileInputRef.current?.click()}
      >
        <input
          ref={fileInputRef}
          type="file"
          accept=".pdf,.txt"
          onChange={handleFileSelect}
          style={{ display: 'none' }}
        />
        
        {!selectedFile ? (
          <div className="drop-zone-content">
            <div className="upload-icon">📤</div>
            <p className="drop-zone-text">
              <strong>Click to upload</strong> or drag and drop
            </p>
            <p className="drop-zone-hint">PDF or TXT files only (max 50MB)</p>
          </div>
        ) : (
          <div className="file-info">
            <div className="file-icon">📄</div>
            <div className="file-details">
              <p className="file-name">{selectedFile.name}</p>
              <p className="file-size">{(selectedFile.size / 1024 / 1024).toFixed(2)} MB</p>
            </div>
            <button
              className="remove-file-btn"
              onClick={(e) => {
                e.stopPropagation();
                handleReset();
              }}
            >
              ✕
            </button>
          </div>
        )}
      </div>

      {selectedFile && (
        <div className="upload-actions">
          <button
            className="upload-btn"
            onClick={handleSubmit}
            disabled={loading}
          >
            {loading ? 'Processing...' : 'Generate Summary'}
          </button>
          <button
            className="reset-btn"
            onClick={handleReset}
            disabled={loading}
          >
            Choose Different File
          </button>
        </div>
      )}
    </div>
  );
}

export default FileUpload;
