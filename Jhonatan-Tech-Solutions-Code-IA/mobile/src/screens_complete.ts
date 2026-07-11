// CHECKPOINT 4 - Mobile Screens

// mobile/src/screens/ProjectsScreen.tsx
import React, { useEffect } from 'react';
import {
  View,
  Text,
  FlatList,
  TouchableOpacity,
  StyleSheet,
  ActivityIndicator,
  Alert,
} from 'react-native';
import { useDispatch, useSelector } from 'react-redux';
import { fetchProjects } from '../store/slices/projectsSlice';
import { RootState, AppDispatch } from '../store';

const ProjectsScreen = ({ navigation }: any) => {
  const dispatch = useDispatch<AppDispatch>();
  const { projects, loading } = useSelector((state: RootState) => state.projects);

  useEffect(() => {
    dispatch(fetchProjects());
  }, [dispatch]);

  const handleProjectPress = (projectId: string) => {
    navigation.navigate('ProjectDetail', { projectId });
  };

  const renderProjectCard = ({ item }: { item: any }) => (
    <TouchableOpacity
      style={styles.projectCard}
      onPress={() => handleProjectPress(item.id)}
    >
      <Text style={styles.projectName}>{item.name}</Text>
      <Text style={styles.projectDesc}>{item.description}</Text>
      <View style={styles.projectFooter}>
        <Text style={styles.projectDate}>
          {new Date(item.created_at).toLocaleDateString()}
        </Text>
        <View style={styles.badge}>
          <Text style={styles.badgeText}>{item.status}</Text>
        </View>
      </View>
    </TouchableOpacity>
  );

  if (loading) {
    return (
      <View style={styles.container}>
        <ActivityIndicator size="large" color="#3498db" />
      </View>
    );
  }

  return (
    <View style={styles.container}>
      {projects.length > 0 ? (
        <FlatList
          data={projects}
          renderItem={renderProjectCard}
          keyExtractor={(item) => item.id}
          contentContainerStyle={styles.listContent}
        />
      ) : (
        <View style={styles.emptyContainer}>
          <Text style={styles.emptyText}>No projects yet</Text>
          <TouchableOpacity style={styles.createButton}>
            <Text style={styles.createButtonText}>Create First Project</Text>
          </TouchableOpacity>
        </View>
      )}
    </View>
  );
};

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: '#2c3e50',
  },
  listContent: {
    padding: 15,
  },
  projectCard: {
    backgroundColor: '#34495e',
    borderRadius: 8,
    padding: 15,
    marginBottom: 10,
    borderLeftWidth: 4,
    borderLeftColor: '#3498db',
  },
  projectName: {
    fontSize: 18,
    fontWeight: 'bold',
    color: '#fff',
    marginBottom: 5,
  },
  projectDesc: {
    fontSize: 14,
    color: '#95a5a6',
    marginBottom: 10,
  },
  projectFooter: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
  },
  projectDate: {
    fontSize: 12,
    color: '#7f8c8d',
  },
  badge: {
    backgroundColor: '#27ae60',
    paddingHorizontal: 10,
    paddingVertical: 4,
    borderRadius: 12,
  },
  badgeText: {
    color: '#fff',
    fontSize: 12,
    fontWeight: 'bold',
  },
  emptyContainer: {
    flex: 1,
    justifyContent: 'center',
    alignItems: 'center',
  },
  emptyText: {
    color: '#95a5a6',
    fontSize: 16,
    marginBottom: 20,
  },
  createButton: {
    backgroundColor: '#3498db',
    paddingHorizontal: 20,
    paddingVertical: 10,
    borderRadius: 8,
  },
  createButtonText: {
    color: '#fff',
    fontWeight: 'bold',
  },
});

export default ProjectsScreen;

// mobile/src/screens/MonitoringScreen.tsx
import React, { useEffect } from 'react';
import {
  View,
  Text,
  StyleSheet,
  ScrollView,
  ActivityIndicator,
} from 'react-native';
import { useDispatch, useSelector } from 'react-redux';
import { fetchMetrics } from '../store/slices/metricsSlice';
import { RootState, AppDispatch } from '../store';

const MetricCard = ({ label, value, unit, color }: any) => (
  <View style={[styles.metricCard, { borderTopColor: color }]}>
    <Text style={styles.metricLabel}>{label}</Text>
    <Text style={styles.metricValue}>{value}</Text>
    {unit && <Text style={styles.metricUnit}>{unit}</Text>}
  </View>
);

const MonitoringScreen = () => {
  const dispatch = useDispatch<AppDispatch>();
  const { metrics, loading } = useSelector((state: RootState) => state.metrics);

  useEffect(() => {
    dispatch(fetchMetrics());
    const interval = setInterval(() => {
      dispatch(fetchMetrics());
    }, 30000); // Refresh every 30 seconds

    return () => clearInterval(interval);
  }, [dispatch]);

  if (loading && !metrics) {
    return (
      <View style={styles.container}>
        <ActivityIndicator size="large" color="#3498db" />
      </View>
    );
  }

  return (
    <ScrollView style={styles.container}>
      <Text style={styles.title}>System Monitoring</Text>

      <View style={styles.section}>
        <Text style={styles.sectionTitle}>API Performance</Text>
        <MetricCard
          label="Response Time"
          value={`${metrics?.responseTime?.avg || 0}ms`}
          color="#3498db"
        />
        <MetricCard
          label="Requests/sec"
          value={metrics?.rps || 0}
          color="#2ecc71"
        />
        <MetricCard
          label="Error Rate"
          value={`${metrics?.errorRate || 0}%`}
          color="#e74c3c"
        />
      </View>

      <View style={styles.section}>
        <Text style={styles.sectionTitle}>System Resources</Text>
        <MetricCard
          label="CPU Usage"
          value={`${metrics?.cpu || 0}%`}
          color="#f39c12"
        />
        <MetricCard
          label="Memory Usage"
          value={`${metrics?.memory || 0}%`}
          color="#e67e22"
        />
        <MetricCard
          label="Disk Usage"
          value={`${metrics?.disk || 0}%`}
          color="#95a5a6"
        />
      </View>

      <View style={styles.section}>
        <Text style={styles.sectionTitle}>Database</Text>
        <MetricCard
          label="Active Connections"
          value={metrics?.dbConnections || 0}
          color="#9b59b6"
        />
        <MetricCard
          label="Query Time"
          value={`${metrics?.queryTime || 0}ms`}
          color="#1abc9c"
        />
      </View>

      <View style={styles.section}>
        <Text style={styles.sectionTitle}>Agents</Text>
        <MetricCard
          label="Active Agents"
          value={metrics?.activeAgents || 0}
          color="#3498db"
        />
        <MetricCard
          label="Queue Length"
          value={metrics?.queueLength || 0}
          color="#e74c3c"
        />
        <MetricCard
          label="Success Rate"
          value={`${metrics?.successRate || 0}%`}
          color="#2ecc71"
        />
      </View>
    </ScrollView>
  );
};

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: '#2c3e50',
    paddingHorizontal: 15,
    paddingVertical: 10,
  },
  title: {
    fontSize: 24,
    fontWeight: 'bold',
    color: '#fff',
    marginBottom: 20,
    marginTop: 10,
  },
  section: {
    marginBottom: 20,
  },
  sectionTitle: {
    fontSize: 16,
    fontWeight: 'bold',
    color: '#3498db',
    marginBottom: 10,
  },
  metricCard: {
    backgroundColor: '#34495e',
    borderRadius: 8,
    padding: 15,
    marginBottom: 10,
    borderTopWidth: 3,
  },
  metricLabel: {
    fontSize: 12,
    color: '#95a5a6',
    marginBottom: 5,
  },
  metricValue: {
    fontSize: 24,
    fontWeight: 'bold',
    color: '#fff',
  },
  metricUnit: {
    fontSize: 12,
    color: '#7f8c8d',
    marginTop: 5,
  },
});

export default MonitoringScreen;

// mobile/src/screens/AlertsScreen.tsx
import React, { useEffect, useState } from 'react';
import {
  View,
  Text,
  FlatList,
  StyleSheet,
  TouchableOpacity,
} from 'react-native';
import axios from 'axios';

const AlertsScreen = () => {
  const [alerts, setAlerts] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchAlerts();
    const interval = setInterval(fetchAlerts, 60000); // Refresh every minute
    return () => clearInterval(interval);
  }, []);

  const fetchAlerts = async () => {
    try {
      const response = await axios.get('/api/v1/alerts', {
        headers: {
          Authorization: `Bearer ${await AsyncStorage.getItem('token')}`,
        },
      });
      setAlerts(response.data.alerts || []);
    } catch (err) {
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  const getSeverityColor = (severity: string) => {
    switch (severity) {
      case 'critical':
        return '#e74c3c';
      case 'warning':
        return '#f39c12';
      case 'info':
        return '#3498db';
      default:
        return '#95a5a6';
    }
  };

  const renderAlert = ({ item }: { item: any }) => (
    <View style={[styles.alertCard, { borderLeftColor: getSeverityColor(item.severity) }]}>
      <View style={styles.alertHeader}>
        <Text style={styles.alertTitle}>{item.title}</Text>
        <View style={[styles.severityBadge, { backgroundColor: getSeverityColor(item.severity) }]}>
          <Text style={styles.severityText}>{item.severity.toUpperCase()}</Text>
        </View>
      </View>
      <Text style={styles.alertMessage}>{item.message}</Text>
      <Text style={styles.alertTime}>
        {new Date(item.created_at).toLocaleString()}
      </Text>
    </View>
  );

  return (
    <View style={styles.container}>
      {alerts.length > 0 ? (
        <FlatList
          data={alerts}
          renderItem={renderAlert}
          keyExtractor={(item) => item.id}
          contentContainerStyle={styles.listContent}
        />
      ) : (
        <View style={styles.emptyContainer}>
          <Text style={styles.emptyText}>No alerts at this time</Text>
        </View>
      )}
    </View>
  );
};

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: '#2c3e50',
  },
  listContent: {
    padding: 15,
  },
  alertCard: {
    backgroundColor: '#34495e',
    borderRadius: 8,
    padding: 15,
    marginBottom: 10,
    borderLeftWidth: 4,
  },
  alertHeader: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    marginBottom: 8,
  },
  alertTitle: {
    fontSize: 16,
    fontWeight: 'bold',
    color: '#fff',
    flex: 1,
  },
  severityBadge: {
    paddingHorizontal: 10,
    paddingVertical: 4,
    borderRadius: 12,
  },
  severityText: {
    color: '#fff',
    fontSize: 10,
    fontWeight: 'bold',
  },
  alertMessage: {
    fontSize: 14,
    color: '#bdc3c7',
    marginBottom: 8,
  },
  alertTime: {
    fontSize: 12,
    color: '#7f8c8d',
  },
  emptyContainer: {
    flex: 1,
    justifyContent: 'center',
    alignItems: 'center',
  },
  emptyText: {
    color: '#95a5a6',
    fontSize: 16,
  },
});

export default AlertsScreen;

// mobile/src/screens/BillingScreen.tsx & SettingsScreen.tsx (simplified)
import React from 'react';
import { View, Text, StyleSheet, ScrollView, TouchableOpacity } from 'react-native';
import { useDispatch } from 'react-redux';
import AsyncStorage from '@react-native-async-storage/async-storage';
import { logout } from '../store/slices/authSlice';

const BillingScreen = () => (
  <View style={styles.container}>
    <ScrollView>
      <Text style={styles.title}>Billing</Text>
      <View style={styles.card}>
        <Text style={styles.label}>Current Plan</Text>
        <Text style={styles.value}>Professional</Text>
      </View>
      <View style={styles.card}>
        <Text style={styles.label}>Usage This Month</Text>
        <Text style={styles.value}>245 / 1000 requests</Text>
      </View>
    </ScrollView>
  </View>
);

const SettingsScreen = () => {
  const dispatch = useDispatch();

  const handleLogout = async () => {
    await AsyncStorage.removeItem('token');
    dispatch(logout());
  };

  return (
    <View style={styles.container}>
      <ScrollView>
        <Text style={styles.title}>Settings</Text>
        <TouchableOpacity style={styles.settingItem}>
          <Text style={styles.settingText}>Notifications</Text>
        </TouchableOpacity>
        <TouchableOpacity style={styles.settingItem}>
          <Text style={styles.settingText}>Privacy</Text>
        </TouchableOpacity>
        <TouchableOpacity style={styles.settingItem}>
          <Text style={styles.settingText}>Account</Text>
        </TouchableOpacity>
        <TouchableOpacity style={[styles.settingItem, styles.dangerItem]} onPress={handleLogout}>
          <Text style={styles.dangerText}>Logout</Text>
        </TouchableOpacity>
      </ScrollView>
    </View>
  );
};

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: '#2c3e50',
  },
  title: {
    fontSize: 24,
    fontWeight: 'bold',
    color: '#fff',
    padding: 15,
  },
  card: {
    backgroundColor: '#34495e',
    margin: 15,
    padding: 15,
    borderRadius: 8,
  },
  label: {
    color: '#95a5a6',
    fontSize: 12,
    marginBottom: 5,
  },
  value: {
    color: '#fff',
    fontSize: 18,
    fontWeight: 'bold',
  },
  settingItem: {
    backgroundColor: '#34495e',
    marginHorizontal: 15,
    marginVertical: 8,
    padding: 15,
    borderRadius: 8,
  },
  settingText: {
    color: '#fff',
    fontSize: 16,
  },
  dangerItem: {
    backgroundColor: '#e74c3c',
  },
  dangerText: {
    color: '#fff',
    fontSize: 16,
    fontWeight: 'bold',
  },
});

export { BillingScreen, SettingsScreen };
