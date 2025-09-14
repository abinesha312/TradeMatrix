import { useState } from 'react'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { Link } from 'react-router-dom'
import { PlusIcon, MagnifyingGlassIcon } from '@heroicons/react/24/outline'
import { ticketingApi } from '../lib/api'
import { useAuthStore } from '../stores/authStore'
import CreateTicketModal from '../components/CreateTicketModal'
import { toast } from 'react-toastify'

interface Ticket {
  id: string
  ticket_number: string
  title: string
  description: string
  issue_type: string
  priority: string
  status: string
  created_at: string
  created_by: {
    full_name: string
  }
  assigned_to?: {
    full_name: string
  }
}

export default function Tickets() {
  const [showCreateModal, setShowCreateModal] = useState(false)
  const [search, setSearch] = useState('')
  const [statusFilter, setStatusFilter] = useState('')
  const [priorityFilter, setPriorityFilter] = useState('')
  const { user } = useAuthStore()
  const queryClient = useQueryClient()

  const { data: ticketsData, isLoading } = useQuery({
    queryKey: ['tickets', { search, status: statusFilter, priority: priorityFilter }],
    queryFn: () => ticketingApi.getTickets({
      search: search || undefined,
      status: statusFilter ? [statusFilter] : undefined,
      priority: priorityFilter ? [priorityFilter] : undefined,
    }).then(res => res.data),
  })

  const createTicketMutation = useMutation({
    mutationFn: ticketingApi.createTicket,
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['tickets'] })
      setShowCreateModal(false)
      toast.success('Ticket created successfully!')
    },
    onError: (error: any) => {
      toast.error(error.response?.data?.detail || 'Failed to create ticket')
    },
  })

  const getStatusBadgeClass = (status: string) => {
    const statusClasses = {
      open: 'status-open',
      'in_progress': 'status-in-progress',
      'ai_resolved': 'status-ai-resolved',
      'human_resolved': 'status-human-resolved',
      'pending_approval': 'status-pending-approval',
      closed: 'status-closed',
      escalated: 'status-escalated',
    }
    return statusClasses[status as keyof typeof statusClasses] || 'status-badge'
  }

  const getPriorityBadgeClass = (priority: string) => {
    const priorityClasses = {
      low: 'priority-low',
      medium: 'priority-medium',
      high: 'priority-high',
      critical: 'priority-critical',
    }
    return priorityClasses[priority as keyof typeof priorityClasses] || 'status-badge'
  }

  const formatDate = (dateString: string) => {
    return new Date(dateString).toLocaleDateString('en-US', {
      year: 'numeric',
      month: 'short',
      day: 'numeric',
      hour: '2-digit',
      minute: '2-digit',
    })
  }

  if (isLoading) {
    return (
      <div className="flex items-center justify-center h-64">
        <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-indigo-600"></div>
      </div>
    )
  }

  return (
    <div>
      <div className="mb-8 flex justify-between items-center">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">Tickets</h1>
          <p className="mt-2 text-gray-600">
            Manage and track all support tickets
          </p>
        </div>
        <button
          onClick={() => setShowCreateModal(true)}
          className="btn btn-primary flex items-center"
        >
          <PlusIcon className="h-5 w-5 mr-2" />
          Create Ticket
        </button>
      </div>

      {/* Filters */}
      <div className="card p-4 mb-6">
        <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
          <div className="relative">
            <MagnifyingGlassIcon className="h-5 w-5 absolute left-3 top-1/2 transform -translate-y-1/2 text-gray-400" />
            <input
              type="text"
              placeholder="Search tickets..."
              value={search}
              onChange={(e) => setSearch(e.target.value)}
              className="form-input pl-10"
            />
          </div>
          <select
            value={statusFilter}
            onChange={(e) => setStatusFilter(e.target.value)}
            className="form-input"
          >
            <option value="">All Statuses</option>
            <option value="open">Open</option>
            <option value="in_progress">In Progress</option>
            <option value="ai_resolved">AI Resolved</option>
            <option value="human_resolved">Human Resolved</option>
            <option value="pending_approval">Pending Approval</option>
            <option value="closed">Closed</option>
            <option value="escalated">Escalated</option>
          </select>
          <select
            value={priorityFilter}
            onChange={(e) => setPriorityFilter(e.target.value)}
            className="form-input"
          >
            <option value="">All Priorities</option>
            <option value="low">Low</option>
            <option value="medium">Medium</option>
            <option value="high">High</option>
            <option value="critical">Critical</option>
          </select>
          <div className="text-sm text-gray-500 flex items-center">
            Total: {ticketsData?.total_count || 0} tickets
          </div>
        </div>
      </div>

      {/* Tickets Table */}
      <div className="card overflow-hidden">
        <div className="overflow-x-auto">
          <table className="min-w-full divide-y divide-gray-200">
            <thead className="bg-gray-50">
              <tr>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                  Ticket
                </th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                  Status
                </th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                  Priority
                </th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                  Type
                </th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                  Created By
                </th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                  Created
                </th>
              </tr>
            </thead>
            <tbody className="bg-white divide-y divide-gray-200">
              {ticketsData?.tickets.map((ticket: Ticket) => (
                <tr key={ticket.id} className="hover:bg-gray-50">
                  <td className="px-6 py-4 whitespace-nowrap">
                    <div>
                      <Link
                        to={`/tickets/${ticket.id}`}
                        className="text-sm font-medium text-indigo-600 hover:text-indigo-900"
                      >
                        {ticket.ticket_number}
                      </Link>
                      <div className="text-sm text-gray-900 font-medium mt-1">
                        {ticket.title}
                      </div>
                      <div className="text-sm text-gray-500 truncate max-w-xs">
                        {ticket.description}
                      </div>
                    </div>
                  </td>
                  <td className="px-6 py-4 whitespace-nowrap">
                    <span className={getStatusBadgeClass(ticket.status)}>
                      {ticket.status.replace('_', ' ').toUpperCase()}
                    </span>
                  </td>
                  <td className="px-6 py-4 whitespace-nowrap">
                    <span className={getPriorityBadgeClass(ticket.priority)}>
                      {ticket.priority.toUpperCase()}
                    </span>
                  </td>
                  <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-900">
                    {ticket.issue_type.replace('_', ' ')}
                  </td>
                  <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-900">
                    {ticket.created_by.full_name}
                  </td>
                  <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-500">
                    {formatDate(ticket.created_at)}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>

        {ticketsData?.tickets.length === 0 && (
          <div className="text-center py-12">
            <div className="text-gray-500">No tickets found</div>
          </div>
        )}
      </div>

      {/* Pagination could go here */}

      {/* Create Ticket Modal */}
      {showCreateModal && (
        <CreateTicketModal
          isOpen={showCreateModal}
          onClose={() => setShowCreateModal(false)}
          onSubmit={(data) => createTicketMutation.mutate(data)}
          isLoading={createTicketMutation.isPending}
        />
      )}
    </div>
  )
}