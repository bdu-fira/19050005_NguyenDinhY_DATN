import React from 'react';
import 'react-native-reanimated';
import { NavigationContainer } from '@react-navigation/native';
import { createBottomTabNavigator } from '@react-navigation/bottom-tabs';
import RecognizeScreen from './screens/RecognizeScreen';
import RegisterScreen from './screens/RegisterScreen';
import SettingsScreen from './screens/SettingsScreen';
import { ApiProvider } from './context/ApiContext';

const Tab = createBottomTabNavigator();

export default function App() {
  return (
    <ApiProvider>
      <NavigationContainer>
        <Tab.Navigator>
          <Tab.Screen name="Recognize" component={RecognizeScreen} />
          <Tab.Screen name="Register" component={RegisterScreen} />
          <Tab.Screen name="Settings" component={SettingsScreen} />
        </Tab.Navigator>
      </NavigationContainer>
    </ApiProvider>
  );
}
