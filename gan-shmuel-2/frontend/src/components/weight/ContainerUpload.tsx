import React, { useState } from 'react';
import {
  Card,
  CardContent,
  Button,
  Alert,
  CircularProgress,
  Typography,
  Box,
  ToggleButton,
  ToggleButtonGroup,
  TextField,
  Chip,
} from '@mui/material';
import { CloudUpload, FolderOpen, FilePresent, Upload } from '@mui/icons-material';
import { useUploadContainers, useUploadContainersByFilename } from '@/hooks';

export const ContainerUpload: React.FC = () => {
  const [uploadMode, setUploadMode] = useState<'file' | 'filename'>('file');
  const [selectedFile, setSelectedFile] = useState<File | null>(null);
  const [filename, setFilename] = useState('');
  const [dragOver, setDragOver] = useState(false);
  const uploadMutation = useUploadContainers();
  const uploadByFilenameMutation = useUploadContainersByFilename();

  const handleFileSelect = (event: React.ChangeEvent<HTMLInputElement>) => {
    const file = event.target.files?.[0];
    if (file) {
      setSelectedFile(file);
    }
  };

  const handleDrop = (event: React.DragEvent) => {
    event.preventDefault();
    setDragOver(false);
    const file = event.dataTransfer.files[0];
    if (file && (file.type === 'text/csv' || file.type === 'application/json')) {
      setSelectedFile(file);
    }
  };

  const handleDragOver = (event: React.DragEvent) => {
    event.preventDefault();
    setDragOver(true);
  };

  const handleDragLeave = () => {
    setDragOver(false);
  };

  const handleFileUpload = async () => {
    if (!selectedFile) return;

    try {
      await uploadMutation.mutateAsync(selectedFile);
      setSelectedFile(null);
      if (document.getElementById('file-input')) {
        (document.getElementById('file-input') as HTMLInputElement).value = '';
      }
    } catch (error) {
      console.error('Error uploading file:', error);
    }
  };

  const handleFilenameUpload = async () => {
    if (!filename.trim()) return;

    try {
      await uploadByFilenameMutation.mutateAsync(filename.trim());
      setFilename('');
    } catch (error) {
      console.error('Error uploading by filename:', error);
    }
  };

  const isFileMode = uploadMode === 'file';
  const isFilenameMode = uploadMode === 'filename';
  const currentMutation = isFileMode ? uploadMutation : uploadByFilenameMutation;
  const canUpload = isFileMode ? selectedFile : filename.trim();

  const handleModeChange = (newMode: 'file' | 'filename') => {
    if (newMode !== uploadMode) {
      setUploadMode(newMode);
      setSelectedFile(null);
      setFilename('');
      if (document.getElementById('file-input')) {
        (document.getElementById('file-input') as HTMLInputElement).value = '';
      }
    }
  };

  return (
    <Card sx={{ height: 'fit-content' }}>
      <CardContent sx={{ p: 3 }}>
        <Box sx={{ mb: 3 }}>
          <Typography variant="h6" gutterBottom sx={{ fontWeight: 600 }}>
            Batch Container Upload
          </Typography>
          <Typography variant="body2" color="text.secondary" sx={{ mb: 2 }}>
            Upload CSV or JSON files with container tara weights
          </Typography>
          
          {/* Upload Mode Toggle */}
          <ToggleButtonGroup
            value={uploadMode}
            exclusive
            onChange={(_, newMode) => newMode && handleModeChange(newMode)}
            size="small"
            sx={{ mb: 2 }}
          >
            <ToggleButton value="file" sx={{ textTransform: 'none', fontWeight: 500 }}>
              <Upload sx={{ mr: 1, fontSize: '1.1rem' }} />
              Upload New File
            </ToggleButton>
            <ToggleButton value="filename" sx={{ textTransform: 'none', fontWeight: 500 }}>
              <FolderOpen sx={{ mr: 1, fontSize: '1.1rem' }} />
              Choose Existing File
            </ToggleButton>
          </ToggleButtonGroup>
        </Box>

        {/* File Upload Mode */}
        {isFileMode && (
          <>
            <Box 
              onDrop={handleDrop}
              onDragOver={handleDragOver}
              onDragLeave={handleDragLeave}
              sx={{
                border: dragOver ? '2px dashed #1565c0' : '2px dashed #e0e0e0',
                borderRadius: 2,
                p: 4,
                textAlign: 'center',
                bgcolor: dragOver ? 'rgba(21, 101, 192, 0.05)' : 'transparent',
                cursor: 'pointer',
                transition: 'all 0.2s ease',
                mb: 2,
                '&:hover': {
                  bgcolor: 'rgba(21, 101, 192, 0.02)',
                  borderColor: '#1565c0',
                },
              }}
              onClick={() => document.getElementById('file-input')?.click()}
            >
              <CloudUpload 
                sx={{ 
                  fontSize: 56, 
                  color: dragOver ? 'primary.main' : 'text.secondary',
                  mb: 2,
                }} 
              />
              <Typography variant="h6" gutterBottom sx={{ fontWeight: 600 }}>
                {dragOver ? 'Drop file here' : 'Upload Container Weights File'}
              </Typography>
              <Typography variant="body2" color="text.secondary" sx={{ mb: 1 }}>
                Drag & drop your file here or click to browse
              </Typography>
              <Chip 
                label="CSV • JSON • up to 10MB" 
                size="small" 
                variant="outlined"
                sx={{ 
                  fontSize: '0.75rem',
                  bgcolor: 'background.paper',
                  border: '1px solid',
                  borderColor: 'divider'
                }}
              />
            </Box>

            <input
              id="file-input"
              type="file"
              onChange={handleFileSelect}
              accept=".csv,.json"
              aria-label="Container weights file"
              style={{ display: 'none' }}
            />
          </>
        )}

        {/* Filename Mode */}
        {isFilenameMode && (
          <Box sx={{ 
            border: '2px solid #e0e0e0',
            borderRadius: 2,
            p: 4,
            textAlign: 'center',
            mb: 2,
          }}>
            <FilePresent 
              sx={{ 
                fontSize: 56, 
                color: 'text.secondary',
                mb: 2,
              }} 
            />
            <Typography variant="h6" gutterBottom sx={{ fontWeight: 600 }}>
              Reference Existing File
            </Typography>
            <Typography variant="body2" color="text.secondary" sx={{ mb: 3 }}>
              Enter the filename of a container weights file already on the server
            </Typography>
            
            <TextField
              fullWidth
              label="Filename"
              placeholder="containers_2024.csv"
              value={filename}
              onChange={(e) => setFilename(e.target.value)}
              helperText="Include file extension (.csv or .json)"
              sx={{
                maxWidth: 400,
                '& .MuiInputBase-input': {
                  textAlign: 'center',
                  fontFamily: 'monospace',
                },
              }}
            />
          </Box>
        )}

        {selectedFile && (
          <Box sx={{ 
            p: 2, 
            bgcolor: 'primary.50', 
            borderRadius: 1, 
            border: '1px solid',
            borderColor: 'primary.200',
            mb: 2,
          }}>
            <Typography variant="body2" sx={{ fontWeight: 500 }} gutterBottom>
              📎 Selected File
            </Typography>
            <Typography variant="body2" color="text.secondary">
              {selectedFile.name} • {(selectedFile.size / 1024).toFixed(1)} KB
            </Typography>
          </Box>
        )}

        {currentMutation.isError && (
          <Alert 
            severity="error" 
            sx={{ 
              mb: 2,
              borderRadius: 2,
              '& .MuiAlert-message': { fontWeight: 500 }
            }}
          >
            <Typography variant="subtitle2" gutterBottom>
              {isFileMode ? 'File Upload Failed' : 'File Reference Failed'}
            </Typography>
            <Typography variant="body2">
              {currentMutation.error?.message || 
                (isFileMode 
                  ? 'Please check your file format and try again' 
                  : 'Please check the filename and ensure the file exists on the server'
                )
              }
            </Typography>
          </Alert>
        )}

        {currentMutation.isSuccess && (
          <Alert 
            severity="success" 
            sx={{ 
              mb: 2,
              borderRadius: 2,
              '& .MuiAlert-message': { fontWeight: 500 }
            }}
          >
            <Typography variant="subtitle2">
              ✅ Container weights {isFileMode ? 'uploaded' : 'loaded'} successfully!
            </Typography>
          </Alert>
        )}

        <Button
          variant="contained"
          color="secondary"
          onClick={isFileMode ? handleFileUpload : handleFilenameUpload}
          disabled={!canUpload || currentMutation.isPending}
          startIcon={currentMutation.isPending ? <CircularProgress size={20} color="inherit" /> : 
            (isFileMode ? <CloudUpload /> : <FilePresent />)
          }
          fullWidth
          sx={{
            py: 1.5,
            fontWeight: 600,
            textTransform: 'none',
            fontSize: '1rem',
          }}
        >
          {currentMutation.isPending 
            ? (isFileMode ? 'Uploading File...' : 'Loading File...') 
            : (isFileMode ? 'Upload Container Weights' : 'Load Container Weights')
          }
        </Button>
      </CardContent>
    </Card>
  );
};