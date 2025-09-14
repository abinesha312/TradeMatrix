import { useQuery } from '@tanstack/react-query'
import {
  TicketIcon,
  CheckCircleIcon,
  ClockIcon,
  ExclamationTriangleIcon,
} from '@heroicons/react/24/outline'
import { ticketingApi } from '../lib/api'

interface AnalyticsData {
  total_tickets: number
  open_tickets: number
  resolved_tickets: number
  ai_resolved_tickets: number
  human_resolved_tickets: number
  pending_approval_tickets: number
  ai_success_rate: number
  tickets_by_priority: Record<string, number>
  tickets_by_type: Record<string, number>
  tickets_by_status: Record<string, number>
}

export default function Dashboard() {
  const { data: analytics, isLoading } = useQuery<AnalyticsData>({
    queryKey: ['analytics'],
    queryFn: () => ticketingApi.getAnalyticsOverview().then(res => res.data),
  })

  const stats = [
    {
      name: 'Total Tickets',
      value: analytics?.total_tickets || 0,
      icon: TicketIcon,
      color: 'bg-blue-500',
    },
    {
      name: 'Open Tickets',
      value: analytics?.open_tickets || 0,
      icon: ClockIcon,
      color: 'bg-yellow-500',
    },
    {
      name: 'Resolved Tickets',
      value: analytics?.resolved_tickets || 0,
      icon: CheckCircleIcon,
      color: 'bg-green-500',
    },
    {
      name: 'AI Success Rate',
      value: analytics?.ai_success_rate ? `${analytics.ai_success_rate.toFixed(1)}%` : '0%',
      icon: ExclamationTriangleIcon,
      color: 'bg-purple-500',
    },
  ]

  if (isLoading) {
    return (
      <div className="flex items-center justify-center h-64">
        <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-indigo-600"></div>
      </div>
    )
  }

  return (
    <div>
      <div className="mb-8">
        <h1 className="text-2xl font-bold text-gray-900">Dashboard</h1>
        <p className="mt-2 text-gray-600">
          Overview of your ticketing system performance
        </p>
      </div>

      {/* Stats Grid */}
      <div className="grid grid-cols-1 gap-5 sm:grid-cols-2 lg:grid-cols-4 mb-8">
        {stats.map((stat) => (
          <div key={stat.name} className="card p-5">
            <div className="flex items-center">
              <div className="flex-shrink-0">
                <div className={`${stat.color} p-3 rounded-lg`}>
                  <stat.icon className="h-6 w-6 text-white" />
                </div>
              </div>
              <div className="ml-5 w-0 flex-1">
                <dl>
                  <dt className="text-sm font-medium text-gray-500 truncate">
                    {stat.name}
                  </dt>
                  <dd className="text-lg font-medium text-gray-900">
                    {stat.value}
                  </dd>
                </dl>
              </div>
            </div>
          </div>
        ))}
      </div>

      {/* Charts Row */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6 mb-8">
        {/* Tickets by Status */}
        <div className="card p-6">
          <h3 className="text-lg font-medium text-gray-900 mb-4">Tickets by Status</h3>
          <div className="space-y-3">
            {Object.entries(analytics?.tickets_by_status || {}).map(([status, count]) => (
              <div key={status} className="flex items-center justify-between">
                <span className="text-sm font-medium text-gray-600 capitalize">
                  {status.replace('_', ' ')}
                </span>
                <div className="flex items-center">
                  <div className="w-32 bg-gray-200 rounded-full h-2 mr-3">
                    <div
                      className="bg-blue-600 h-2 rounded-full"
                      style={{
                        width: `${((count / (analytics?.total_tickets || 1)) * 100)}%`,
                      }}
                    ></div>
                  </div>
                  <span className="text-sm font-medium text-gray-900 min-w-[2rem] text-right">
                    {count}
                  </span>
                </div>
              </div>
            ))}
          </div>
        </div>

        {/* Tickets by Priority */}
        <div className="card p-6">
          <h3 className="text-lg font-medium text-gray-900 mb-4">Tickets by Priority</h3>
          <div className="space-y-3">
            {Object.entries(analytics?.tickets_by_priority || {}).map(([priority, count]) => {
              const colors = {
                low: 'bg-gray-400',
                medium: 'bg-blue-500',
                high: 'bg-orange-500',
                critical: 'bg-red-500',
              }
              return (
                <div key={priority} className="flex items-center justify-between">
                  <span className="text-sm font-medium text-gray-600 capitalize">
                    {priority}
                  </span>
                  <div className="flex items-center">
                    <div className="w-32 bg-gray-200 rounded-full h-2 mr-3">
                      <div
                        className={`${colors[priority as keyof typeof colors] || 'bg-gray-400'} h-2 rounded-full`}
                        style={{
                          width: `${((count / (analytics?.total_tickets || 1)) * 100)}%`,
                        }}
                      ></div>
                    </div>
                    <span className="text-sm font-medium text-gray-900 min-w-[2rem] text-right">
                      {count}
                    </span>
                  </div>
                </div>
              )
            })}
          </div>
        </div>
      </div>

      {/* Resolution Breakdown */}
      <div className="card p-6">
        <h3 className="text-lg font-medium text-gray-900 mb-4">Resolution Breakdown</h3>
        <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
          <div className="text-center">
            <div className="text-3xl font-bold text-green-600">
              {analytics?.ai_resolved_tickets || 0}
            </div>
            <div className="text-sm text-gray-500">AI Resolved</div>
          </div>
          <div className="text-center">
            <div className="text-3xl font-bold text-purple-600">
              {analytics?.human_resolved_tickets || 0}
            </div>
            <div className="text-sm text-gray-500">Human Resolved</div>
          </div>
          <div className="text-center">
            <div className="text-3xl font-bold text-orange-600">
              {analytics?.pending_approval_tickets || 0}
            </div>
            <div className="text-sm text-gray-500">Pending Approval</div>
          </div>
        </div>
      </div>
    </div>
  )
}