import React from 'react';
import { View, TextInput } from 'react-native';
import { useApi } from '../context/ApiContext';

export default function SettingsScreen() {
  const { apiHost, setApiHost } = useApi();

  return (
    <View style={{ padding: 16 }}>
      <TextInput
        placeholder="API Host"
        value={apiHost}
        onChangeText={setApiHost}
        style={{
          borderWidth: 1,
          borderColor: '#ccc',
          padding: 10,
        }}
      />
    </View>
  );
}
