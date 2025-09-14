import { useQuery } from '@tanstack/react-query'
import { ticketingApi } from '../lib/api'

export default function Analytics() {
  const { data: analytics, isLoading } = useQuery({
    queryKey: ['analytics'],
    queryFn: () => ticketingApi.getAnalyticsOverview().then(res => res.data),
  })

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
        <h1 className="text-2xl font-bold text-gray-900">Analytics</h1>
        <p className="mt-2 text-gray-600">
          Detailed analytics and insights for your ticketing system
        </p>
      </div>

      {/* Metrics Grid */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6 mb-8">
        <div className="card p-6">
          <h3 className="text-lg font-medium text-gray-900 mb-4">AI Performance</h3>
          <div className="space-y-3">
            <div className="flex justify-between">
              <span className="text-sm text-gray-600">Success Rate</span>
              <span className="text-sm font-medium">
                {analytics?.ai_success_rate?.toFixed(1) || 0}%
              </span>
            </div>
            <div className="flex justify-between">
              <span className="text-sm text-gray-600">AI Resolved</span>
              <span className="text-sm font-medium">{analytics?.ai_resolved_tickets || 0}</span>
            </div>
            <div className="flex justify-between">
              <span className="text-sm text-gray-600">Human Resolved</span>
              <span className="text-sm font-medium">{analytics?.human_resolved_tickets || 0}</span>
            </div>
          </div>
        </div>

        <div className="card p-6">
          <h3 className="text-lg font-medium text-gray-900 mb-4">Ticket Volume</h3>
          <div className="space-y-3">
            <div className="flex justify-between">
              <span className="text-sm text-gray-600">Total Tickets</span>
              <span className="text-sm font-medium">{analytics?.total_tickets || 0}</span>
            </div>
            <div className="flex justify-between">
              <span className="text-sm text-gray-600">Open</span>
              <span className="text-sm font-medium">{analytics?.open_tickets || 0}</span>
            </div>
            <div className="flex justify-between">
              <span className="text-sm text-gray-600">Resolved</span>
              <span className="text-sm font-medium">{analytics?.resolved_tickets || 0}</span>
            </div>
          </div>
        </div>

        <div className="card p-6">
          <h3 className="text-lg font-medium text-gray-900 mb-4">Pending Actions</h3>
          <div className="space-y-3">
            <div className="flex justify-between">
              <span className="text-sm text-gray-600">Pending Approval</span>
              <span className="text-sm font-medium">{analytics?.pending_approval_tickets || 0}</span>
            </div>
          </div>
        </div>
      </div>

      {/* Detailed Breakdowns */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <div className="card p-6">
          <h3 className="text-lg font-medium text-gray-900 mb-4">Tickets by Type</h3>
          <div className="space-y-3">
            {Object.entries(analytics?.tickets_by_type || {}).map(([type, count]) => (
              <div key={type} className="flex items-center justify-between">
                <span className="text-sm font-medium text-gray-600 capitalize">
                  {type.replace('_', ' ')}
                </span>
                <div className="flex items-center">
                  <div className="w-24 bg-gray-200 rounded-full h-2 mr-3">
                    <div
                      className="bg-indigo-600 h-2 rounded-full"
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

        <div className="card p-6">
          <h3 className="text-lg font-medium text-gray-900 mb-4">Resolution Trends</h3>
          <div className="h-64 flex items-center justify-center text-gray-500">
            Chart visualization would go here
            <br />
            (Chart.js integration can be added)
          </div>
        </div>
      </div>
    </div>
  )
}