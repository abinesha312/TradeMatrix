import { useQuery } from '@tanstack/react-query'
import { PlusIcon, UserCircleIcon } from '@heroicons/react/24/outline'
import { ticketingApi } from '../lib/api'
import { useAuthStore } from '../stores/authStore'

interface User {
  id: string
  username: string
  email: string
  full_name: string
  role: string
  is_active: boolean
  created_at: string
}

export default function Users() {
  const { user: currentUser } = useAuthStore()
  
  const { data: users, isLoading } = useQuery<User[]>({
    queryKey: ['users'],
    queryFn: () => ticketingApi.getUsers().then(res => res.data),
    enabled: currentUser?.role === 'admin' || currentUser?.role === 'agent',
  })

  const formatDate = (dateString: string) => {
    return new Date(dateString).toLocaleDateString('en-US', {
      year: 'numeric',
      month: 'short',
      day: 'numeric',
    })
  }

  const getRoleBadgeClass = (role: string) => {
    const roleClasses = {
      admin: 'bg-red-100 text-red-800',
      agent: 'bg-blue-100 text-blue-800',
      user: 'bg-gray-100 text-gray-800',
    }
    return roleClasses[role as keyof typeof roleClasses] || 'bg-gray-100 text-gray-800'
  }

  // Check permissions
  if (currentUser?.role !== 'admin' && currentUser?.role !== 'agent') {
    return (
      <div className="text-center py-12">
        <div className="text-gray-500">
          You don't have permission to view this page.
        </div>
      </div>
    )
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
          <h1 className="text-2xl font-bold text-gray-900">Users</h1>
          <p className="mt-2 text-gray-600">
            Manage system users and their roles
          </p>
        </div>
        {currentUser?.role === 'admin' && (
          <button className="btn btn-primary flex items-center">
            <PlusIcon className="h-5 w-5 mr-2" />
            Add User
          </button>
        )}
      </div>

      {/* Users Grid */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
        {users?.map((user) => (
          <div key={user.id} className="card p-6">
            <div className="flex items-center space-x-4">
              <UserCircleIcon className="h-12 w-12 text-gray-400" />
              <div className="flex-1">
                <h3 className="text-lg font-medium text-gray-900">
                  {user.full_name}
                </h3>
                <p className="text-sm text-gray-500">@{user.username}</p>
                <p className="text-sm text-gray-500">{user.email}</p>
              </div>
            </div>
            
            <div className="mt-4 flex items-center justify-between">
              <span className={`status-badge ${getRoleBadgeClass(user.role)}`}>
                {user.role.toUpperCase()}
              </span>
              <span className={`status-badge ${user.is_active ? 'bg-green-100 text-green-800' : 'bg-red-100 text-red-800'}`}>
                {user.is_active ? 'Active' : 'Inactive'}
              </span>
            </div>
            
            <div className="mt-4 text-sm text-gray-500">
              Joined {formatDate(user.created_at)}
            </div>
          </div>
        ))}
      </div>

      {users?.length === 0 && (
        <div className="text-center py-12">
          <div className="text-gray-500">No users found</div>
        </div>
      )}
    </div>
  )
}