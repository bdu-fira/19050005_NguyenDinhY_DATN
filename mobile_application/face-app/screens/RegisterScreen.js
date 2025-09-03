import React, { useState } from 'react';
import { View, TextInput, Button, Alert } from 'react-native';
import { Camera } from 'expo-camera';
import * as ImagePicker from 'expo-image-picker';
import { useApi } from '../context/ApiContext';

export default function RegisterScreen() {
  const { apiHost } = useApi();
  const [name, setName] = useState('');
  const [photo, setPhoto] = useState(null);

  const captureImage = async () => {
    const cameraPerm = await Camera.requestCameraPermissionsAsync();
    if (!cameraPerm.granted) return;
    const result = await ImagePicker.launchCameraAsync({ cameraType: 'front' });
    if (!result.canceled) {
      setPhoto(result.assets[0]);
    }
  };

  const handleSubmit = async () => {
    if (!name || !photo) {
      Alert.alert('Missing', 'Please enter name and take photo');
      return;
    }

    const formData = new FormData();
    formData.append('name', name);
    formData.append('file', {
      uri: photo.uri,
      type: 'image/jpeg',
      name: 'face.jpg',
    });

    try {
      const res = await fetch(`${apiHost}/face-register/`, {
        method: 'POST',
        body: formData,
        headers: {
          'Content-Type': 'multipart/form-data',
        },
      });
      const data = await res.json();
      Alert.alert('Success', data.message || 'Registered');
    } catch (err) {
      Alert.alert('Error', 'Registration failed');
    }
  };

  return (
    <View style={{ padding: 16 }}>
      <TextInput
        placeholder="Enter name"
        value={name}
        onChangeText={setName}
        style={{
          borderWidth: 1,
          borderColor: '#ccc',
          padding: 10,
          marginBottom: 10,
        }}
      />
      <Button title="Capture Face" onPress={captureImage} />
      <View style={{ height: 10 }} />
      <Button title="Register" onPress={handleSubmit} />
    </View>
  );
}
