import { useForm } from 'react-hook-form'
import { XMarkIcon } from '@heroicons/react/24/outline'

interface CreateTicketForm {
  title: string
  description: string
  issue_type: string
  priority: string
}

interface CreateTicketModalProps {
  isOpen: boolean
  onClose: () => void
  onSubmit: (data: CreateTicketForm) => void
  isLoading: boolean
}

export default function CreateTicketModal({
  isOpen,
  onClose,
  onSubmit,
  isLoading,
}: CreateTicketModalProps) {
  const {
    register,
    handleSubmit,
    formState: { errors },
    reset,
  } = useForm<CreateTicketForm>()

  const handleFormSubmit = (data: CreateTicketForm) => {
    onSubmit(data)
    reset()
  }

  if (!isOpen) return null

  return (
    <div className="fixed inset-0 z-50 overflow-y-auto">
      <div className="flex items-center justify-center min-h-screen pt-4 px-4 pb-20 text-center sm:block sm:p-0">
        <div className="fixed inset-0 bg-gray-500 bg-opacity-75 transition-opacity" onClick={onClose} />

        <div className="inline-block align-bottom bg-white rounded-lg px-4 pt-5 pb-4 text-left overflow-hidden shadow-xl transform transition-all sm:my-8 sm:align-middle sm:max-w-lg sm:w-full sm:p-6">
          <div className="flex justify-between items-center mb-4">
            <h3 className="text-lg font-medium text-gray-900">Create New Ticket</h3>
            <button
              onClick={onClose}
              className="text-gray-400 hover:text-gray-500"
            >
              <XMarkIcon className="h-6 w-6" />
            </button>
          </div>

          <form onSubmit={handleSubmit(handleFormSubmit)} className="space-y-4">
            <div>
              <label className="form-label">Title</label>
              <input
                {...register('title', { required: 'Title is required' })}
                type="text"
                className="form-input"
                placeholder="Brief description of the issue"
              />
              {errors.title && (
                <p className="mt-1 text-sm text-red-600">{errors.title.message}</p>
              )}
            </div>

            <div>
              <label className="form-label">Description</label>
              <textarea
                {...register('description', { required: 'Description is required' })}
                rows={4}
                className="form-input"
                placeholder="Detailed description of the issue"
              />
              {errors.description && (
                <p className="mt-1 text-sm text-red-600">{errors.description.message}</p>
              )}
            </div>

            <div>
              <label className="form-label">Issue Type</label>
              <select
                {...register('issue_type', { required: 'Issue type is required' })}
                className="form-input"
              >
                <option value="">Select issue type</option>
                <option value="technical">Technical</option>
                <option value="account">Account</option>
                <option value="billing">Billing</option>
                <option value="feature_request">Feature Request</option>
                <option value="bug_report">Bug Report</option>
                <option value="general">General</option>
              </select>
              {errors.issue_type && (
                <p className="mt-1 text-sm text-red-600">{errors.issue_type.message}</p>
              )}
            </div>

            <div>
              <label className="form-label">Priority</label>
              <select
                {...register('priority', { required: 'Priority is required' })}
                className="form-input"
              >
                <option value="">Select priority</option>
                <option value="low">Low</option>
                <option value="medium">Medium</option>
                <option value="high">High</option>
                <option value="critical">Critical</option>
              </select>
              {errors.priority && (
                <p className="mt-1 text-sm text-red-600">{errors.priority.message}</p>
              )}
            </div>

            <div className="flex justify-end space-x-3 pt-4">
              <button
                type="button"
                onClick={onClose}
                className="btn btn-secondary"
              >
                Cancel
              </button>
              <button
                type="submit"
                disabled={isLoading}
                className="btn btn-primary"
              >
                {isLoading ? 'Creating...' : 'Create Ticket'}
              </button>
            </div>
          </form>
        </div>
      </div>
    </div>
  )
}