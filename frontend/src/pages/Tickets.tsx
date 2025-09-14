import React, { useState, useEffect } from 'react';
import {
  Box,
  Paper,
  Typography,
  Button,
  Dialog,
  DialogTitle,
  DialogContent,
  DialogActions,
  TextField,
  MenuItem,
  Chip,
  IconButton,
  Tooltip,
} from '@mui/material';
import { DataGrid, GridColDef, GridRenderCellParams } from '@mui/x-data-grid';
import {
  Add as AddIcon,
  SmartToy as AIIcon,
  Person as PersonIcon,
  CheckCircle as ApproveIcon,
  Refresh as RefreshIcon,
} from '@mui/icons-material';
import axios from 'axios';
import { format } from 'date-fns';

interface Ticket {
  id: number;
  title: string;
  description: string;
  issue_type: string;
  priority: string;
  status: string;
  resolution_type: string | null;
  resolution_details: string | null;
  created_at: string;
  resolution_time: string | null;
}

const Tickets: React.FC = () => {
  const [tickets, setTickets] = useState<Ticket[]>([]);
  const [loading, setLoading] = useState(true);
  const [openDialog, setOpenDialog] = useState(false);
  const [selectedTicket, setSelectedTicket] = useState<Ticket | null>(null);
  const [formData, setFormData] = useState({
    title: '',
    description: '',
    issue_type: 'support',
    priority: 'medium',
    auto_resolve: true,
  });

  useEffect(() => {
    fetchTickets();
  }, []);

  const fetchTickets = async () => {
    setLoading(true);
    try {
      const response = await axios.get('/api/tickets');
      setTickets(response.data);
    } catch (error) {
      console.error('Error fetching tickets:', error);
    } finally {
      setLoading(false);
    }
  };

  const handleCreateTicket = async () => {
    try {
      await axios.post('/api/tickets', formData);
      setOpenDialog(false);
      setFormData({
        title: '',
        description: '',
        issue_type: 'support',
        priority: 'medium',
        auto_resolve: true,
      });
      fetchTickets();
    } catch (error) {
      console.error('Error creating ticket:', error);
    }
  };

  const handleResolve = async (ticketId: number, useAI: boolean) => {
    try {
      await axios.post(`/api/tickets/${ticketId}/resolve`, {
        use_ai: useAI,
        solution: useAI ? '' : 'Manual resolution by support agent',
      });
      fetchTickets();
    } catch (error) {
      console.error('Error resolving ticket:', error);
    }
  };

  const handleApprove = async (ticketId: number) => {
    try {
      await axios.post(`/api/tickets/${ticketId}/approve`);
      fetchTickets();
    } catch (error) {
      console.error('Error approving ticket:', error);
    }
  };

  const getStatusChip = (status: string) => {
    const statusConfig: Record<string, { color: any; label: string }> = {
      open: { color: 'info', label: 'Open' },
      in_progress: { color: 'warning', label: 'In Progress' },
      escalated: { color: 'error', label: 'Escalated' },
      pending_approval: { color: 'warning', label: 'Pending Approval' },
      resolved: { color: 'success', label: 'Resolved' },
      closed: { color: 'default', label: 'Closed' },
    };

    const config = statusConfig[status] || { color: 'default', label: status };
    return <Chip label={config.label} color={config.color} size="small" />;
  };

  const getPriorityChip = (priority: string) => {
    const priorityConfig: Record<string, { color: any }> = {
      low: { color: 'default' },
      medium: { color: 'info' },
      high: { color: 'warning' },
      critical: { color: 'error' },
    };

    const config = priorityConfig[priority] || { color: 'default' };
    return <Chip label={priority.toUpperCase()} color={config.color} size="small" />;
  };

  const columns: GridColDef[] = [
    { field: 'id', headerName: 'ID', width: 70 },
    { field: 'title', headerName: 'Title', width: 250 },
    {
      field: 'issue_type',
      headerName: 'Type',
      width: 120,
      renderCell: (params) => (
        <Chip label={params.value} size="small" variant="outlined" />
      ),
    },
    {
      field: 'priority',
      headerName: 'Priority',
      width: 100,
      renderCell: (params) => getPriorityChip(params.value),
    },
    {
      field: 'status',
      headerName: 'Status',
      width: 150,
      renderCell: (params) => getStatusChip(params.value),
    },
    {
      field: 'resolution_type',
      headerName: 'Resolution',
      width: 120,
      renderCell: (params) => {
        if (!params.value) return '-';
        return params.value === 'AI' ? (
          <Chip icon={<AIIcon />} label="AI" size="small" color="primary" />
        ) : params.value === 'human' ? (
          <Chip icon={<PersonIcon />} label="Human" size="small" color="secondary" />
        ) : (
          <Chip label={params.value} size="small" />
        );
      },
    },
    {
      field: 'created_at',
      headerName: 'Created',
      width: 150,
      renderCell: (params) => format(new Date(params.value), 'MMM dd, yyyy HH:mm'),
    },
    {
      field: 'actions',
      headerName: 'Actions',
      width: 200,
      renderCell: (params: GridRenderCellParams) => {
        const ticket = params.row as Ticket;
        return (
          <Box>
            {ticket.status === 'open' && (
              <>
                <Tooltip title="Resolve with AI">
                  <IconButton
                    size="small"
                    onClick={() => handleResolve(ticket.id, true)}
                    color="primary"
                  >
                    <AIIcon />
                  </IconButton>
                </Tooltip>
                <Tooltip title="Manual Resolution">
                  <IconButton
                    size="small"
                    onClick={() => handleResolve(ticket.id, false)}
                    color="secondary"
                  >
                    <PersonIcon />
                  </IconButton>
                </Tooltip>
              </>
            )}
            {ticket.status === 'pending_approval' && (
              <Tooltip title="Approve Resolution">
                <IconButton
                  size="small"
                  onClick={() => handleApprove(ticket.id)}
                  color="success"
                >
                  <ApproveIcon />
                </IconButton>
              </Tooltip>
            )}
          </Box>
        );
      },
    },
  ];

  return (
    <Box>
      <Box display="flex" justifyContent="space-between" alignItems="center" mb={3}>
        <Typography variant="h4">Tickets</Typography>
        <Box>
          <Button
            variant="outlined"
            startIcon={<RefreshIcon />}
            onClick={fetchTickets}
            sx={{ mr: 2 }}
          >
            Refresh
          </Button>
          <Button
            variant="contained"
            startIcon={<AddIcon />}
            onClick={() => setOpenDialog(true)}
          >
            New Ticket
          </Button>
        </Box>
      </Box>

      <Paper sx={{ height: 600, width: '100%' }}>
        <DataGrid
          rows={tickets}
          columns={columns}
          pageSizeOptions={[10, 25, 50]}
          loading={loading}
          checkboxSelection
          disableRowSelectionOnClick
          onRowClick={(params) => setSelectedTicket(params.row as Ticket)}
        />
      </Paper>

      {/* Create Ticket Dialog */}
      <Dialog open={openDialog} onClose={() => setOpenDialog(false)} maxWidth="sm" fullWidth>
        <DialogTitle>Create New Ticket</DialogTitle>
        <DialogContent>
          <TextField
            autoFocus
            margin="dense"
            label="Title"
            fullWidth
            variant="outlined"
            value={formData.title}
            onChange={(e) => setFormData({ ...formData, title: e.target.value })}
            sx={{ mb: 2 }}
          />
          <TextField
            margin="dense"
            label="Description"
            fullWidth
            variant="outlined"
            multiline
            rows={4}
            value={formData.description}
            onChange={(e) => setFormData({ ...formData, description: e.target.value })}
            sx={{ mb: 2 }}
          />
          <TextField
            select
            margin="dense"
            label="Issue Type"
            fullWidth
            variant="outlined"
            value={formData.issue_type}
            onChange={(e) => setFormData({ ...formData, issue_type: e.target.value })}
            sx={{ mb: 2 }}
          >
            <MenuItem value="bug">Bug</MenuItem>
            <MenuItem value="feature">Feature</MenuItem>
            <MenuItem value="support">Support</MenuItem>
            <MenuItem value="maintenance">Maintenance</MenuItem>
          </TextField>
          <TextField
            select
            margin="dense"
            label="Priority"
            fullWidth
            variant="outlined"
            value={formData.priority}
            onChange={(e) => setFormData({ ...formData, priority: e.target.value })}
            sx={{ mb: 2 }}
          >
            <MenuItem value="low">Low</MenuItem>
            <MenuItem value="medium">Medium</MenuItem>
            <MenuItem value="high">High</MenuItem>
            <MenuItem value="critical">Critical</MenuItem>
          </TextField>
          <TextField
            select
            margin="dense"
            label="Auto-resolve with AI"
            fullWidth
            variant="outlined"
            value={formData.auto_resolve ? 'yes' : 'no'}
            onChange={(e) =>
              setFormData({ ...formData, auto_resolve: e.target.value === 'yes' })
            }
          >
            <MenuItem value="yes">Yes</MenuItem>
            <MenuItem value="no">No</MenuItem>
          </TextField>
        </DialogContent>
        <DialogActions>
          <Button onClick={() => setOpenDialog(false)}>Cancel</Button>
          <Button onClick={handleCreateTicket} variant="contained">
            Create
          </Button>
        </DialogActions>
      </Dialog>

      {/* Ticket Details Dialog */}
      {selectedTicket && (
        <Dialog
          open={!!selectedTicket}
          onClose={() => setSelectedTicket(null)}
          maxWidth="md"
          fullWidth
        >
          <DialogTitle>Ticket Details #{selectedTicket.id}</DialogTitle>
          <DialogContent>
            <Box sx={{ mb: 2 }}>
              <Typography variant="h6">{selectedTicket.title}</Typography>
              <Box display="flex" gap={1} mt={1}>
                {getStatusChip(selectedTicket.status)}
                {getPriorityChip(selectedTicket.priority)}
                <Chip label={selectedTicket.issue_type} size="small" variant="outlined" />
              </Box>
            </Box>
            <Typography variant="body1" paragraph>
              {selectedTicket.description}
            </Typography>
            {selectedTicket.resolution_details && (
              <Box sx={{ mt: 2, p: 2, bgcolor: 'grey.100', borderRadius: 1 }}>
                <Typography variant="subtitle2" gutterBottom>
                  Resolution Details:
                </Typography>
                <Typography variant="body2">{selectedTicket.resolution_details}</Typography>
              </Box>
            )}
            <Box sx={{ mt: 2 }}>
              <Typography variant="caption" display="block">
                Created: {format(new Date(selectedTicket.created_at), 'PPpp')}
              </Typography>
              {selectedTicket.resolution_time && (
                <Typography variant="caption" display="block">
                  Resolved: {format(new Date(selectedTicket.resolution_time), 'PPpp')}
                </Typography>
              )}
            </Box>
          </DialogContent>
          <DialogActions>
            <Button onClick={() => setSelectedTicket(null)}>Close</Button>
          </DialogActions>
        </Dialog>
      )}
    </Box>
  );
};

export default Tickets;