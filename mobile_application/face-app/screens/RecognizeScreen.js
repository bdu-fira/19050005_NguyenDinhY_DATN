import React, { useState, useRef } from 'react';
import { View, Text, Alert, ActivityIndicator, TouchableOpacity, StyleSheet } from 'react-native';
import CameraView from '../components/CameraView';
import { useApi } from '../context/ApiContext';

export default function RecognizeScreen() {
  const { apiHost } = useApi();
  const [loading, setLoading] = useState(false);
  const [capturedPhoto, setCapturedPhoto] = useState(null);
  const cameraRef = useRef(null);

  const handleCaptureAndRecognize = async () => {
    if (!cameraRef.current || loading) return;

    setLoading(true);
    try {
      const photo = await cameraRef.current.takePictureAsync({ quality: 0.8, base64: false });
      setCapturedPhoto(photo);

      const formData = new FormData();
      formData.append('file', {
        uri: photo.uri,
        type: 'image/jpeg',
        name: 'face.jpg',
      });

      const res = await fetch(`${apiHost}/recognize/`, {
        method: 'POST',
        body: formData,
        headers: {
          'Content-Type': 'multipart/form-data',
        },
      });

      const data = await res.json();
      Alert.alert('Result', `Label: ${data.label}\nConfidence: ${data.confidence}\nLiveness Score: ${data.liveness_score} \nIs live: ${data.is_live}`);
    } catch (err) {
      Alert.alert('Error', 'Recognition failed');
    } finally {
      setLoading(false);
      setCapturedPhoto(null);
    }
  };

  return (
    <View style={styles.container}>
      <CameraView ref={cameraRef} />

      <View style={styles.buttonContainer}>
        {loading && (
          <ActivityIndicator size="large" color="#0000ff" style={styles.loader} />
        )}

        <TouchableOpacity
          style={[
            styles.button,
            loading && styles.buttonDisabled
          ]}
          onPress={handleCaptureAndRecognize}
          disabled={loading}
        >
          <Text style={styles.buttonText}>
            {loading ? 'Processing...' : 'Capture & Recognize'}
          </Text>
        </TouchableOpacity>
      </View>
    </View>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
  },
  buttonContainer: {
    position: 'absolute',
    bottom: 50,
    left: 20,
    right: 20,
    alignItems: 'center',
  },
  button: {
    backgroundColor: '#007AFF',
    paddingHorizontal: 30,
    paddingVertical: 15,
    borderRadius: 25,
    minWidth: 200,
    alignItems: 'center',
  },
  buttonDisabled: {
    backgroundColor: '#CCCCCC',
  },
  buttonText: {
    color: 'white',
    fontSize: 16,
    fontWeight: 'bold',
  },
  loader: {
    marginBottom: 10,
  },
});
