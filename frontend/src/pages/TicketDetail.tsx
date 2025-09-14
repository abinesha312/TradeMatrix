import { useParams } from 'react-router-dom'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { useState } from 'react'
import { useForm } from 'react-hook-form'
import { 
  ArrowLeftIcon,
  ChatBubbleLeftIcon,
  CpuChipIcon,
  UserIcon,
} from '@heroicons/react/24/outline'
import { Link } from 'react-router-dom'
import { ticketingApi } from '../lib/api'
import { useAuthStore } from '../stores/authStore'
import { toast } from 'react-toastify'

interface Ticket {
  id: string
  ticket_number: string
  title: string
  description: string
  issue_type: string
  priority: string
  status: string
  resolution_details?: string
  ai_confidence_score?: number
  created_at: string
  resolved_at?: string
  created_by: {
    full_name: string
  }
  assigned_to?: {
    full_name: string
  }
}

interface Comment {
  id: string
  content: string
  is_internal: boolean
  created_at: string
  user: {
    full_name: string
    role: string
  }
}

interface CommentForm {
  content: string
  is_internal: boolean
}

export default function TicketDetail() {
  const { id } = useParams<{ id: string }>()
  const { user } = useAuthStore()
  const queryClient = useQueryClient()
  const [showCommentForm, setShowCommentForm] = useState(false)

  const { data: ticket, isLoading: ticketLoading } = useQuery<Ticket>({
    queryKey: ['ticket', id],
    queryFn: () => ticketingApi.getTicket(id!).then(res => res.data),
    enabled: !!id,
  })

  const { data: comments, isLoading: commentsLoading } = useQuery<Comment[]>({
    queryKey: ['ticket-comments', id],
    queryFn: () => ticketingApi.getTicketComments(id!).then(res => res.data),
    enabled: !!id,
  })

  const {
    register,
    handleSubmit,
    reset,
    formState: { errors },
  } = useForm<CommentForm>()

  const addCommentMutation = useMutation({
    mutationFn: (data: CommentForm) => ticketingApi.createComment({
      ...data,
      ticket_id: id!,
    }),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['ticket-comments', id] })
      reset()
      setShowCommentForm(false)
      toast.success('Comment added successfully!')
    },
    onError: (error: any) => {
      toast.error(error.response?.data?.detail || 'Failed to add comment')
    },
  })

  const triggerAIMutation = useMutation({
    mutationFn: () => ticketingApi.triggerAIResolution(id!, { force_retry: true }),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['ticket', id] })
      toast.success('AI resolution triggered!')
    },
    onError: (error: any) => {
      toast.error(error.response?.data?.detail || 'Failed to trigger AI resolution')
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

  const onSubmitComment = (data: CommentForm) => {
    addCommentMutation.mutate(data)
  }

  if (ticketLoading) {
    return (
      <div className="flex items-center justify-center h-64">
        <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-indigo-600"></div>
      </div>
    )
  }

  if (!ticket) {
    return <div className="text-center py-12">Ticket not found</div>
  }

  const canTriggerAI = user?.role === 'admin' || user?.role === 'agent'
  const canAddInternalComments = user?.role === 'admin' || user?.role === 'agent'

  return (
    <div>
      {/* Header */}
      <div className="mb-8">
        <Link
          to="/tickets"
          className="inline-flex items-center text-sm text-gray-500 hover:text-gray-700 mb-4"
        >
          <ArrowLeftIcon className="h-4 w-4 mr-2" />
          Back to Tickets
        </Link>
        
        <div className="flex justify-between items-start">
          <div>
            <h1 className="text-2xl font-bold text-gray-900">
              {ticket.ticket_number}
            </h1>
            <h2 className="text-xl text-gray-600 mt-1">{ticket.title}</h2>
          </div>
          
          <div className="flex space-x-2">
            <span className={getStatusBadgeClass(ticket.status)}>
              {ticket.status.replace('_', ' ').toUpperCase()}
            </span>
            <span className={getPriorityBadgeClass(ticket.priority)}>
              {ticket.priority.toUpperCase()}
            </span>
          </div>
        </div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Main Content */}
        <div className="lg:col-span-2 space-y-6">
          {/* Ticket Details */}
          <div className="card p-6">
            <h3 className="text-lg font-medium text-gray-900 mb-4">Description</h3>
            <div className="prose prose-sm max-w-none">
              <p className="text-gray-700 whitespace-pre-wrap">{ticket.description}</p>
            </div>

            {ticket.resolution_details && (
              <div className="mt-6 pt-6 border-t border-gray-200">
                <h4 className="text-md font-medium text-gray-900 mb-2">Resolution</h4>
                <div className="bg-green-50 border border-green-200 rounded-md p-4">
                  <p className="text-green-800 whitespace-pre-wrap">{ticket.resolution_details}</p>
                  {ticket.ai_confidence_score && (
                    <div className="mt-2 text-sm text-green-600">
                      AI Confidence: {(ticket.ai_confidence_score * 100).toFixed(1)}%
                    </div>
                  )}
                </div>
              </div>
            )}
          </div>

          {/* Comments */}
          <div className="card p-6">
            <div className="flex justify-between items-center mb-4">
              <h3 className="text-lg font-medium text-gray-900">Comments</h3>
              <button
                onClick={() => setShowCommentForm(!showCommentForm)}
                className="btn btn-primary btn-sm flex items-center"
              >
                <ChatBubbleLeftIcon className="h-4 w-4 mr-2" />
                Add Comment
              </button>
            </div>

            {/* Add Comment Form */}
            {showCommentForm && (
              <div className="mb-6 p-4 border border-gray-200 rounded-lg">
                <form onSubmit={handleSubmit(onSubmitComment)} className="space-y-4">
                  <div>
                    <textarea
                      {...register('content', { required: 'Comment is required' })}
                      rows={4}
                      className="form-input"
                      placeholder="Add your comment..."
                    />
                    {errors.content && (
                      <p className="mt-1 text-sm text-red-600">{errors.content.message}</p>
                    )}
                  </div>
                  
                  {canAddInternalComments && (
                    <div className="flex items-center">
                      <input
                        {...register('is_internal')}
                        type="checkbox"
                        id="is_internal"
                        className="h-4 w-4 text-indigo-600 focus:ring-indigo-500 border-gray-300 rounded"
                      />
                      <label htmlFor="is_internal" className="ml-2 text-sm text-gray-700">
                        Internal comment (not visible to ticket creator)
                      </label>
                    </div>
                  )}
                  
                  <div className="flex justify-end space-x-3">
                    <button
                      type="button"
                      onClick={() => setShowCommentForm(false)}
                      className="btn btn-secondary"
                    >
                      Cancel
                    </button>
                    <button
                      type="submit"
                      disabled={addCommentMutation.isPending}
                      className="btn btn-primary"
                    >
                      {addCommentMutation.isPending ? 'Adding...' : 'Add Comment'}
                    </button>
                  </div>
                </form>
              </div>
            )}

            {/* Comments List */}
            <div className="space-y-4">
              {commentsLoading ? (
                <div className="text-center py-4">Loading comments...</div>
              ) : comments?.length === 0 ? (
                <div className="text-center py-8 text-gray-500">No comments yet</div>
              ) : (
                comments?.map((comment) => (
                  <div
                    key={comment.id}
                    className={`border rounded-lg p-4 ${
                      comment.is_internal ? 'bg-yellow-50 border-yellow-200' : 'bg-gray-50 border-gray-200'
                    }`}
                  >
                    <div className="flex items-start justify-between mb-2">
                      <div className="flex items-center space-x-2">
                        <span className="font-medium text-gray-900">
                          {comment.user.full_name}
                        </span>
                        <span className="text-sm text-gray-500">
                          {comment.user.role}
                        </span>
                        {comment.is_internal && (
                          <span className="text-xs bg-yellow-200 text-yellow-800 px-2 py-1 rounded-full">
                            Internal
                          </span>
                        )}
                      </div>
                      <span className="text-sm text-gray-500">
                        {formatDate(comment.created_at)}
                      </span>
                    </div>
                    <p className="text-gray-700 whitespace-pre-wrap">{comment.content}</p>
                  </div>
                ))
              )}
            </div>
          </div>
        </div>

        {/* Sidebar */}
        <div className="space-y-6">
          {/* Ticket Info */}
          <div className="card p-6">
            <h3 className="text-lg font-medium text-gray-900 mb-4">Ticket Information</h3>
            <dl className="space-y-3">
              <div>
                <dt className="text-sm font-medium text-gray-500">Type</dt>
                <dd className="text-sm text-gray-900 capitalize">
                  {ticket.issue_type.replace('_', ' ')}
                </dd>
              </div>
              <div>
                <dt className="text-sm font-medium text-gray-500">Created By</dt>
                <dd className="text-sm text-gray-900">{ticket.created_by.full_name}</dd>
              </div>
              {ticket.assigned_to && (
                <div>
                  <dt className="text-sm font-medium text-gray-500">Assigned To</dt>
                  <dd className="text-sm text-gray-900">{ticket.assigned_to.full_name}</dd>
                </div>
              )}
              <div>
                <dt className="text-sm font-medium text-gray-500">Created</dt>
                <dd className="text-sm text-gray-900">{formatDate(ticket.created_at)}</dd>
              </div>
              {ticket.resolved_at && (
                <div>
                  <dt className="text-sm font-medium text-gray-500">Resolved</dt>
                  <dd className="text-sm text-gray-900">{formatDate(ticket.resolved_at)}</dd>
                </div>
              )}
            </dl>
          </div>

          {/* Actions */}
          {canTriggerAI && (
            <div className="card p-6">
              <h3 className="text-lg font-medium text-gray-900 mb-4">Actions</h3>
              <div className="space-y-3">
                <button
                  onClick={() => triggerAIMutation.mutate()}
                  disabled={triggerAIMutation.isPending}
                  className="w-full btn btn-primary flex items-center justify-center"
                >
                  <CpuChipIcon className="h-4 w-4 mr-2" />
                  {triggerAIMutation.isPending ? 'Processing...' : 'Trigger AI Resolution'}
                </button>
              </div>
            </div>
          )}
        </div>
      </div>
    </div>
  )
}