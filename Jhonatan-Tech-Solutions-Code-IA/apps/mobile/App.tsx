import React, { useState, useEffect } from 'react';
import {
  SafeAreaView,
  ScrollView,
  View,
  Text,
  TextInput,
  TouchableOpacity,
  Alert,
  ActivityIndicator,
  Modal,
} from 'react-native';

const API_URL = 'http://localhost:8000';

const App = () => {
  const [apps, setApps] = useState([]);
  const [loading, setLoading] = useState(true);
  const [modalVisible, setModalVisible] = useState(false);
  const [newApp, setNewApp] = useState({ name: '', description: '', framework: 'python' });

  useEffect(() => {
    fetchApps();
  }, []);

  const fetchApps = async () => {
    try {
      const response = await fetch(`${API_URL}/api/apps`);
      const data = await response.json();
      setApps(data);
    } catch (error) {
      console.error(error);
      Alert.alert('Error', 'Failed to fetch apps');
    } finally {
      setLoading(false);
    }
  };

  const createApp = async () => {
    try {
      const response = await fetch(`${API_URL}/api/apps`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(newApp),
      });
      if (response.ok) {
        setModalVisible(false);
        setNewApp({ name: '', description: '', framework: 'python' });
        fetchApps();
      }
    } catch (error) {
      Alert.alert('Error', 'Failed to create app');
    }
  };

  const deleteApp = async (id: string) => {
    Alert.alert('Delete', 'Are you sure?', [
      { text: 'Cancel', style: 'cancel' },
      {
        text: 'Delete',
        style: 'destructive',
        onPress: async () => {
          await fetch(`${API_URL}/api/apps/${id}`, { method: 'DELETE' });
          fetchApps();
        },
      },
    ]);
  };

  if (loading) {
    return (
      <View style={{ flex: 1, justifyContent: 'center', alignItems: 'center', backgroundColor: '#111827' }}>
        <ActivityIndicator size="large" color="#3B82F6" />
      </View>
    );
  }

  return (
    <SafeAreaView style={{ flex: 1, backgroundColor: '#111827' }}>
      <View style={{ padding: 20 }}>
        <Text style={{ fontSize: 24, fontWeight: 'bold', color: 'white', marginBottom: 8 }}>
          JHONATAN CODE AI
        </Text>
        <Text style={{ color: '#9CA3AF', marginBottom: 20 }}>AI-Powered Software Engineering</Text>

        <TouchableOpacity
          onPress={() => setModalVisible(true)}
          style={{ backgroundColor: '#3B82F6', padding: 15, borderRadius: 10, marginBottom: 20 }}
        >
          <Text style={{ color: 'white', textAlign: 'center', fontWeight: 'bold' }}>+ New Application</Text>
        </TouchableOpacity>

        <ScrollView>
          {apps.length === 0 ? (
            <Text style={{ color: '#6B7280', textAlign: 'center', marginTop: 50 }}>
              No applications yet. Create your first app!
            </Text>
          ) : (
            apps.map((app: any) => (
              <View key={app.id} style={{ backgroundColor: '#1F2937', padding: 15, borderRadius: 10, marginBottom: 10 }}>
                <View style={{ flexDirection: 'row', justifyContent: 'space-between', alignItems: 'center' }}>
                  <Text style={{ color: 'white', fontWeight: 'bold', fontSize: 16 }}>{app.name}</Text>
                  <TouchableOpacity onPress={() => deleteApp(app.id)}>
                    <Text style={{ color: '#EF4444' }}>Delete</Text>
                  </TouchableOpacity>
                </View>
                <Text style={{ color: '#9CA3AF', marginTop: 5 }}>{app.description || 'No description'}</Text>
                <Text style={{ color: '#6B7280', fontSize: 12, marginTop: 5 }}>{app.framework}</Text>
              </View>
            ))
          )}
        </ScrollView>
      </View>

      <Modal animationType="slide" transparent={true} visible={modalVisible}>
        <View style={{ flex: 1, justifyContent: 'center', alignItems: 'center', backgroundColor: 'rgba(0,0,0,0.5)' }}>
          <View style={{ backgroundColor: '#1F2937', padding: 20, borderRadius: 10, width: '90%' }}>
            <Text style={{ color: 'white', fontSize: 20, fontWeight: 'bold', marginBottom: 15 }}>New Application</Text>
            <TextInput
              placeholder="Name"
              placeholderTextColor="#9CA3AF"
              value={newApp.name}
              onChangeText={(text) => setNewApp({ ...newApp, name: text })}
              style={{ backgroundColor: '#374151', color: 'white', padding: 10, borderRadius: 5, marginBottom: 10 }}
            />
            <TextInput
              placeholder="Description"
              placeholderTextColor="#9CA3AF"
              value={newApp.description}
              onChangeText={(text) => setNewApp({ ...newApp, description: text })}
              style={{ backgroundColor: '#374151', color: 'white', padding: 10, borderRadius: 5, marginBottom: 10 }}
            />
            <TouchableOpacity onPress={createApp} style={{ backgroundColor: '#3B82F6', padding: 12, borderRadius: 5, marginTop: 10 }}>
              <Text style={{ color: 'white', textAlign: 'center', fontWeight: 'bold' }}>Create</Text>
            </TouchableOpacity>
            <TouchableOpacity onPress={() => setModalVisible(false)} style={{ marginTop: 10 }}>
              <Text style={{ color: '#9CA3AF', textAlign: 'center' }}>Cancel</Text>
            </TouchableOpacity>
          </View>
        </View>
      </Modal>
    </SafeAreaView>
  );
};

export default App;