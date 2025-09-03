import React, { useEffect, useRef, useState, forwardRef, useImperativeHandle } from 'react';
import { View, Text } from 'react-native';
import { CameraView, useCameraPermissions } from 'expo-camera';

const CameraComponent = forwardRef(({ onFaceDetected, autoCapture }, ref) => {
  const cameraRef = useRef(null);
  const [permission, requestPermission] = useCameraPermissions();

  // Expose takePictureAsync method to parent component
  useImperativeHandle(ref, () => ({
    takePictureAsync: async (options) => {
      if (cameraRef.current) {
        return await cameraRef.current.takePictureAsync(options);
      }
      return null;
    }
  }));

  useEffect(() => {
    if (!permission) {
      requestPermission();
    }
  }, [permission, requestPermission]);

  const capturePhoto = async () => {
    if (cameraRef.current) {
      const photo = await cameraRef.current.takePictureAsync({ skipProcessing: true });
      onFaceDetected(photo);
    }
  };

  useEffect(() => {
    if (autoCapture && permission?.granted) {
      // Tự chụp sau 1-2s nếu autoCapture
      const timer = setTimeout(() => {
        capturePhoto();
      }, 2000);
      return () => clearTimeout(timer);
    }
  }, [autoCapture, permission?.granted]);

  if (!permission) return <Text>Requesting permission...</Text>;
  if (!permission.granted) return <Text>No access to camera</Text>;

  return (
    <CameraView
      ref={cameraRef}
      style={{ flex: 1 }}
      facing="front"
    />
  );
});

// Set display name for debugging
CameraComponent.displayName = 'CameraComponent';

export default CameraComponent;