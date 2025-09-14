import React, { useEffect, useState } from 'react';
import {
  Grid,
  Paper,
  Typography,
  Box,
  Card,
  CardContent,
  CircularProgress,
  LinearProgress,
} from '@mui/material';
import {
  ConfirmationNumber as TicketIcon,
  CheckCircle as ResolvedIcon,
  Schedule as PendingIcon,
  TrendingUp as TrendingUpIcon,
  SmartToy as AIIcon,
  Person as HumanIcon,
} from '@mui/icons-material';
import {
  LineChart,
  Line,
  BarChart,
  Bar,
  PieChart,
  Pie,
  Cell,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  Legend,
  ResponsiveContainer,
} from 'recharts';
import axios from 'axios';
import { format } from 'date-fns';

interface AnalyticsSummary {
  total_tickets: number;
  open_tickets: number;
  resolved_tickets: number;
  escalated_tickets: number;
  ai_resolved: number;
  human_resolved: number;
  pending_approval: number;
  avg_resolution_time_hours: number;
  ai_success_rate: number;
  escalation_rate: number;
}

interface TrendData {
  date: string;
  tickets_created: number;
  tickets_resolved: number;
  ai_resolutions: number;
  human_resolutions: number;
}

const COLORS = ['#667eea', '#764ba2', '#f093fb', '#f5576c'];

const Dashboard: React.FC = () => {
  const [summary, setSummary] = useState<AnalyticsSummary | null>(null);
  const [trends, setTrends] = useState<TrendData[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchData();
  }, []);

  const fetchData = async () => {
    try {
      const [summaryRes, trendsRes] = await Promise.all([
        axios.get('/api/analytics/summary'),
        axios.get('/api/analytics/trends?days=7'),
      ]);

      setSummary(summaryRes.data);
      setTrends(
        trendsRes.data.map((item: TrendData) => ({
          ...item,
          date: format(new Date(item.date), 'MMM dd'),
        }))
      );
    } catch (error) {
      console.error('Error fetching dashboard data:', error);
    } finally {
      setLoading(false);
    }
  };

  if (loading) {
    return (
      <Box display="flex" justifyContent="center" alignItems="center" minHeight="60vh">
        <CircularProgress />
      </Box>
    );
  }

  if (!summary) {
    return <Typography>Error loading dashboard data</Typography>;
  }

  const pieData = [
    { name: 'AI Resolved', value: summary.ai_resolved },
    { name: 'Human Resolved', value: summary.human_resolved },
    { name: 'Pending', value: summary.pending_approval },
    { name: 'Open', value: summary.open_tickets },
  ];

  return (
    <Box>
      <Typography variant="h4" gutterBottom sx={{ mb: 3 }}>
        Dashboard Overview
      </Typography>

      <Grid container spacing={3}>
        {/* Summary Cards */}
        <Grid item xs={12} sm={6} md={3}>
          <Card sx={{ background: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)' }}>
            <CardContent>
              <Box display="flex" alignItems="center" justifyContent="space-between">
                <Box>
                  <Typography color="white" variant="h6">
                    Total Tickets
                  </Typography>
                  <Typography color="white" variant="h3">
                    {summary.total_tickets}
                  </Typography>
                </Box>
                <TicketIcon sx={{ fontSize: 48, color: 'white', opacity: 0.8 }} />
              </Box>
            </CardContent>
          </Card>
        </Grid>

        <Grid item xs={12} sm={6} md={3}>
          <Card sx={{ background: 'linear-gradient(135deg, #f093fb 0%, #f5576c 100%)' }}>
            <CardContent>
              <Box display="flex" alignItems="center" justifyContent="space-between">
                <Box>
                  <Typography color="white" variant="h6">
                    Open Tickets
                  </Typography>
                  <Typography color="white" variant="h3">
                    {summary.open_tickets}
                  </Typography>
                </Box>
                <PendingIcon sx={{ fontSize: 48, color: 'white', opacity: 0.8 }} />
              </Box>
            </CardContent>
          </Card>
        </Grid>

        <Grid item xs={12} sm={6} md={3}>
          <Card sx={{ background: 'linear-gradient(135deg, #4facfe 0%, #00f2fe 100%)' }}>
            <CardContent>
              <Box display="flex" alignItems="center" justifyContent="space-between">
                <Box>
                  <Typography color="white" variant="h6">
                    Resolved
                  </Typography>
                  <Typography color="white" variant="h3">
                    {summary.resolved_tickets}
                  </Typography>
                </Box>
                <ResolvedIcon sx={{ fontSize: 48, color: 'white', opacity: 0.8 }} />
              </Box>
            </CardContent>
          </Card>
        </Grid>

        <Grid item xs={12} sm={6} md={3}>
          <Card sx={{ background: 'linear-gradient(135deg, #fa709a 0%, #fee140 100%)' }}>
            <CardContent>
              <Box display="flex" alignItems="center" justifyContent="space-between">
                <Box>
                  <Typography color="white" variant="h6">
                    AI Success Rate
                  </Typography>
                  <Typography color="white" variant="h3">
                    {summary.ai_success_rate.toFixed(1)}%
                  </Typography>
                </Box>
                <AIIcon sx={{ fontSize: 48, color: 'white', opacity: 0.8 }} />
              </Box>
            </CardContent>
          </Card>
        </Grid>

        {/* AI vs Human Resolution */}
        <Grid item xs={12} md={6}>
          <Paper sx={{ p: 3, height: '100%' }}>
            <Typography variant="h6" gutterBottom>
              Resolution Breakdown
            </Typography>
            <Box sx={{ mt: 2 }}>
              <Box display="flex" justifyContent="space-between" alignItems="center" mb={2}>
                <Box display="flex" alignItems="center">
                  <AIIcon sx={{ mr: 1, color: '#667eea' }} />
                  <Typography>AI Resolved</Typography>
                </Box>
                <Typography variant="h6">{summary.ai_resolved}</Typography>
              </Box>
              <LinearProgress
                variant="determinate"
                value={(summary.ai_resolved / (summary.ai_resolved + summary.human_resolved)) * 100}
                sx={{ height: 10, borderRadius: 5, mb: 3 }}
              />

              <Box display="flex" justifyContent="space-between" alignItems="center" mb={2}>
                <Box display="flex" alignItems="center">
                  <HumanIcon sx={{ mr: 1, color: '#764ba2' }} />
                  <Typography>Human Resolved</Typography>
                </Box>
                <Typography variant="h6">{summary.human_resolved}</Typography>
              </Box>
              <LinearProgress
                variant="determinate"
                value={(summary.human_resolved / (summary.ai_resolved + summary.human_resolved)) * 100}
                sx={{ 
                  height: 10, 
                  borderRadius: 5,
                  '& .MuiLinearProgress-bar': {
                    backgroundColor: '#764ba2',
                  },
                }}
              />
            </Box>

            <Box sx={{ mt: 3 }}>
              <Typography variant="body2" color="text.secondary">
                Average Resolution Time: {summary.avg_resolution_time_hours.toFixed(1)} hours
              </Typography>
              <Typography variant="body2" color="text.secondary">
                Escalation Rate: {summary.escalation_rate.toFixed(1)}%
              </Typography>
            </Box>
          </Paper>
        </Grid>

        {/* Ticket Distribution Pie Chart */}
        <Grid item xs={12} md={6}>
          <Paper sx={{ p: 3, height: '100%' }}>
            <Typography variant="h6" gutterBottom>
              Ticket Distribution
            </Typography>
            <ResponsiveContainer width="100%" height={300}>
              <PieChart>
                <Pie
                  data={pieData}
                  cx="50%"
                  cy="50%"
                  labelLine={false}
                  label={(entry) => `${entry.name}: ${entry.value}`}
                  outerRadius={80}
                  fill="#8884d8"
                  dataKey="value"
                >
                  {pieData.map((entry, index) => (
                    <Cell key={`cell-${index}`} fill={COLORS[index % COLORS.length]} />
                  ))}
                </Pie>
                <Tooltip />
              </PieChart>
            </ResponsiveContainer>
          </Paper>
        </Grid>

        {/* Trends Chart */}
        <Grid item xs={12}>
          <Paper sx={{ p: 3 }}>
            <Typography variant="h6" gutterBottom>
              7-Day Ticket Trends
            </Typography>
            <ResponsiveContainer width="100%" height={300}>
              <LineChart data={trends}>
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis dataKey="date" />
                <YAxis />
                <Tooltip />
                <Legend />
                <Line
                  type="monotone"
                  dataKey="tickets_created"
                  stroke="#667eea"
                  name="Created"
                  strokeWidth={2}
                />
                <Line
                  type="monotone"
                  dataKey="tickets_resolved"
                  stroke="#764ba2"
                  name="Resolved"
                  strokeWidth={2}
                />
                <Line
                  type="monotone"
                  dataKey="ai_resolutions"
                  stroke="#4facfe"
                  name="AI Resolved"
                  strokeWidth={2}
                />
                <Line
                  type="monotone"
                  dataKey="human_resolutions"
                  stroke="#f093fb"
                  name="Human Resolved"
                  strokeWidth={2}
                />
              </LineChart>
            </ResponsiveContainer>
          </Paper>
        </Grid>
      </Grid>
    </Box>
  );
};

export default Dashboard;