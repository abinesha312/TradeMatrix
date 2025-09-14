import React, { useState, useEffect } from 'react';
import {
  Box,
  Paper,
  Typography,
  Grid,
  Card,
  CardContent,
  CircularProgress,
  FormControl,
  InputLabel,
  Select,
  MenuItem,
  Chip,
} from '@mui/material';
import {
  BarChart,
  Bar,
  LineChart,
  Line,
  PieChart,
  Pie,
  Cell,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  Legend,
  ResponsiveContainer,
  RadarChart,
  PolarGrid,
  PolarAngleAxis,
  PolarRadiusAxis,
  Radar,
} from 'recharts';
import axios from 'axios';
import { format, subDays } from 'date-fns';

interface AIEffectiveness {
  total_ai_attempts: number;
  successful_resolutions: number;
  failed_resolutions: number;
  success_rate: number;
  avg_confidence_score: number;
  common_failure_reasons: Array<{ reason: string; count: number }>;
}

interface TrendData {
  date: string;
  tickets_created: number;
  tickets_resolved: number;
  ai_resolutions: number;
  human_resolutions: number;
}

const COLORS = ['#667eea', '#764ba2', '#f093fb', '#f5576c', '#4facfe', '#00f2fe'];

const Analytics: React.FC = () => {
  const [aiMetrics, setAiMetrics] = useState<AIEffectiveness | null>(null);
  const [trends, setTrends] = useState<TrendData[]>([]);
  const [timeRange, setTimeRange] = useState(30);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchAnalytics();
  }, [timeRange]);

  const fetchAnalytics = async () => {
    setLoading(true);
    try {
      const [aiRes, trendsRes] = await Promise.all([
        axios.get('/api/analytics/ai-effectiveness'),
        axios.get(`/api/analytics/trends?days=${timeRange}`),
      ]);

      setAiMetrics(aiRes.data);
      setTrends(
        trendsRes.data.map((item: TrendData) => ({
          ...item,
          date: format(new Date(item.date), timeRange > 7 ? 'MMM dd' : 'EEE'),
        }))
      );
    } catch (error) {
      console.error('Error fetching analytics:', error);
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

  if (!aiMetrics) {
    return <Typography>Error loading analytics data</Typography>;
  }

  const performanceData = [
    { subject: 'Success Rate', value: aiMetrics.success_rate, fullMark: 100 },
    { subject: 'Confidence', value: aiMetrics.avg_confidence_score * 100, fullMark: 100 },
    { subject: 'Attempts', value: Math.min((aiMetrics.total_ai_attempts / 100) * 100, 100), fullMark: 100 },
    { subject: 'Resolved', value: (aiMetrics.successful_resolutions / aiMetrics.total_ai_attempts) * 100, fullMark: 100 },
  ];

  const resolutionPieData = [
    { name: 'AI Successful', value: aiMetrics.successful_resolutions },
    { name: 'AI Failed', value: aiMetrics.failed_resolutions },
  ];

  const volumeData = trends.map(t => ({
    date: t.date,
    volume: t.tickets_created + t.tickets_resolved,
  }));

  return (
    <Box>
      <Box display="flex" justifyContent="space-between" alignItems="center" mb={3}>
        <Typography variant="h4">Analytics & AI Performance</Typography>
        <FormControl variant="outlined" size="small" sx={{ minWidth: 120 }}>
          <InputLabel>Time Range</InputLabel>
          <Select
            value={timeRange}
            onChange={(e) => setTimeRange(Number(e.target.value))}
            label="Time Range"
          >
            <MenuItem value={7}>7 Days</MenuItem>
            <MenuItem value={30}>30 Days</MenuItem>
            <MenuItem value={90}>90 Days</MenuItem>
          </Select>
        </FormControl>
      </Box>

      <Grid container spacing={3}>
        {/* AI Performance Metrics */}
        <Grid item xs={12} md={4}>
          <Card sx={{ height: '100%', background: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)' }}>
            <CardContent>
              <Typography variant="h6" color="white" gutterBottom>
                AI Performance Score
              </Typography>
              <Box display="flex" alignItems="center" justifyContent="center" my={3}>
                <Box position="relative" display="inline-flex">
                  <CircularProgress
                    variant="determinate"
                    value={aiMetrics.success_rate}
                    size={120}
                    thickness={4}
                    sx={{ color: 'white' }}
                  />
                  <Box
                    top={0}
                    left={0}
                    bottom={0}
                    right={0}
                    position="absolute"
                    display="flex"
                    alignItems="center"
                    justifyContent="center"
                  >
                    <Typography variant="h4" component="div" color="white">
                      {aiMetrics.success_rate.toFixed(0)}%
                    </Typography>
                  </Box>
                </Box>
              </Box>
              <Typography variant="body2" color="white" align="center">
                Success Rate
              </Typography>
              <Box mt={2}>
                <Typography variant="body2" color="white">
                  Total Attempts: {aiMetrics.total_ai_attempts}
                </Typography>
                <Typography variant="body2" color="white">
                  Successful: {aiMetrics.successful_resolutions}
                </Typography>
                <Typography variant="body2" color="white">
                  Failed: {aiMetrics.failed_resolutions}
                </Typography>
              </Box>
            </CardContent>
          </Card>
        </Grid>

        {/* AI Performance Radar */}
        <Grid item xs={12} md={8}>
          <Paper sx={{ p: 3, height: '100%' }}>
            <Typography variant="h6" gutterBottom>
              AI Performance Metrics
            </Typography>
            <ResponsiveContainer width="100%" height={300}>
              <RadarChart data={performanceData}>
                <PolarGrid />
                <PolarAngleAxis dataKey="subject" />
                <PolarRadiusAxis angle={90} domain={[0, 100]} />
                <Radar name="AI Performance" dataKey="value" stroke="#667eea" fill="#667eea" fillOpacity={0.6} />
              </RadarChart>
            </ResponsiveContainer>
          </Paper>
        </Grid>

        {/* Resolution Trends */}
        <Grid item xs={12}>
          <Paper sx={{ p: 3 }}>
            <Typography variant="h6" gutterBottom>
              Resolution Trends ({timeRange} Days)
            </Typography>
            <ResponsiveContainer width="100%" height={350}>
              <LineChart data={trends}>
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis dataKey="date" />
                <YAxis />
                <Tooltip />
                <Legend />
                <Line type="monotone" dataKey="ai_resolutions" stroke="#667eea" name="AI Resolutions" strokeWidth={2} />
                <Line type="monotone" dataKey="human_resolutions" stroke="#764ba2" name="Human Resolutions" strokeWidth={2} />
                <Line type="monotone" dataKey="tickets_created" stroke="#f093fb" name="Tickets Created" strokeWidth={2} strokeDasharray="5 5" />
              </LineChart>
            </ResponsiveContainer>
          </Paper>
        </Grid>

        {/* Common Failure Reasons */}
        <Grid item xs={12} md={6}>
          <Paper sx={{ p: 3, height: '100%' }}>
            <Typography variant="h6" gutterBottom>
              Common AI Failure Reasons
            </Typography>
            {aiMetrics.common_failure_reasons.length > 0 ? (
              <ResponsiveContainer width="100%" height={300}>
                <BarChart data={aiMetrics.common_failure_reasons} layout="horizontal">
                  <CartesianGrid strokeDasharray="3 3" />
                  <XAxis type="number" />
                  <YAxis dataKey="reason" type="category" width={150} />
                  <Tooltip />
                  <Bar dataKey="count" fill="#f5576c" />
                </BarChart>
              </ResponsiveContainer>
            ) : (
              <Box display="flex" alignItems="center" justifyContent="center" height={300}>
                <Typography color="text.secondary">No failure data available</Typography>
              </Box>
            )}
          </Paper>
        </Grid>

        {/* Volume Analysis */}
        <Grid item xs={12} md={6}>
          <Paper sx={{ p: 3, height: '100%' }}>
            <Typography variant="h6" gutterBottom>
              Ticket Volume Analysis
            </Typography>
            <ResponsiveContainer width="100%" height={300}>
              <BarChart data={volumeData}>
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis dataKey="date" />
                <YAxis />
                <Tooltip />
                <Bar dataKey="volume" fill="#4facfe" />
              </BarChart>
            </ResponsiveContainer>
          </Paper>
        </Grid>

        {/* AI Resolution Distribution */}
        <Grid item xs={12} md={6}>
          <Paper sx={{ p: 3 }}>
            <Typography variant="h6" gutterBottom>
              AI Resolution Distribution
            </Typography>
            <ResponsiveContainer width="100%" height={300}>
              <PieChart>
                <Pie
                  data={resolutionPieData}
                  cx="50%"
                  cy="50%"
                  labelLine={false}
                  label={(entry) => `${entry.name}: ${entry.value}`}
                  outerRadius={80}
                  fill="#8884d8"
                  dataKey="value"
                >
                  {resolutionPieData.map((entry, index) => (
                    <Cell key={`cell-${index}`} fill={COLORS[index % COLORS.length]} />
                  ))}
                </Pie>
                <Tooltip />
              </PieChart>
            </ResponsiveContainer>
          </Paper>
        </Grid>

        {/* Key Insights */}
        <Grid item xs={12} md={6}>
          <Paper sx={{ p: 3 }}>
            <Typography variant="h6" gutterBottom>
              Key Insights
            </Typography>
            <Box display="flex" flexDirection="column" gap={2}>
              <Box>
                <Typography variant="subtitle2" color="text.secondary">
                  Average Confidence Score
                </Typography>
                <Typography variant="h4">
                  {(aiMetrics.avg_confidence_score * 100).toFixed(1)}%
                </Typography>
              </Box>
              <Divider />
              <Box>
                <Typography variant="subtitle2" color="text.secondary">
                  Total AI Attempts
                </Typography>
                <Typography variant="h4">
                  {aiMetrics.total_ai_attempts}
                </Typography>
              </Box>
              <Divider />
              <Box>
                <Typography variant="subtitle2" color="text.secondary">
                  AI Efficiency Rate
                </Typography>
                <Box display="flex" alignItems="center" gap={1}>
                  <Typography variant="h4">
                    {((aiMetrics.successful_resolutions / aiMetrics.total_ai_attempts) * 100).toFixed(1)}%
                  </Typography>
                  {aiMetrics.success_rate > 70 ? (
                    <Chip label="Excellent" color="success" size="small" />
                  ) : aiMetrics.success_rate > 50 ? (
                    <Chip label="Good" color="info" size="small" />
                  ) : (
                    <Chip label="Needs Improvement" color="warning" size="small" />
                  )}
                </Box>
              </Box>
            </Box>
          </Paper>
        </Grid>
      </Grid>
    </Box>
  );
};

// Add missing import
import { Divider } from '@mui/material';

export default Analytics;