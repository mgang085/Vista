import { useEffect, useState } from 'react'
import {
  Box,
  Card,
  CardContent,
  Grid,
  Typography,
  CircularProgress,
} from '@mui/material'
import {
  Router as SwitchIcon,
  Wifi as WifiIcon,
  Router as GatewayIcon,
  CheckCircle as HealthyIcon,
} from '@mui/icons-material'
import axios from 'axios'

interface DeviceSummary {
  total_devices: number
  switches: number
  access_points: number
  gateways: number
  healthy: number
  warning: number
  down: number
}

export default function Dashboard() {
  const [loading, setLoading] = useState(true)
  const [summary, setSummary] = useState<DeviceSummary | null>(null)

  useEffect(() => {
    fetchDashboardData()
  }, [])

  const fetchDashboardData = async () => {
    try {
      const response = await axios.get('/api/v1/dashboard/summary')
      setSummary(response.data.device_summary)
    } catch (error) {
      console.error('Failed to fetch dashboard data:', error)
    } finally {
      setLoading(false)
    }
  }

  if (loading) {
    return (
      <Box display="flex" justifyContent="center" alignItems="center" minHeight="400px">
        <CircularProgress />
      </Box>
    )
  }

  const StatCard = ({ title, value, icon }: any) => (
    <Card>
      <CardContent>
        <Box display="flex" alignItems="center" justifyContent="space-between">
          <Box>
            <Typography color="textSecondary" gutterBottom>
              {title}
            </Typography>
            <Typography variant="h4">{value}</Typography>
          </Box>
          {icon}
        </Box>
      </CardContent>
    </Card>
  )

  return (
    <Box>
      <Typography variant="h4" gutterBottom>
        Dashboard
      </Typography>

      <Grid container spacing={3} sx={{ mt: 2 }}>
        <Grid item xs={12} sm={6} md={3}>
          <StatCard
            title="Total Devices"
            value={summary?.total_devices || 0}
            icon={<SwitchIcon fontSize="large" color="primary" />}
          />
        </Grid>
        <Grid item xs={12} sm={6} md={3}>
          <StatCard
            title="Switches"
            value={summary?.switches || 0}
            icon={<SwitchIcon fontSize="large" color="secondary" />}
          />
        </Grid>
        <Grid item xs={12} sm={6} md={3}>
          <StatCard
            title="Access Points"
            value={summary?.access_points || 0}
            icon={<WifiIcon fontSize="large" color="info" />}
          />
        </Grid>
        <Grid item xs={12} sm={6} md={3}>
          <StatCard
            title="Gateways"
            value={summary?.gateways || 0}
            icon={<GatewayIcon fontSize="large" color="success" />}
          />
        </Grid>

        <Grid item xs={12} sm={6} md={4}>
          <Card>
            <CardContent>
              <Typography color="textSecondary" gutterBottom>
                Healthy Devices
              </Typography>
              <Typography variant="h4" color="success.main">
                {summary?.healthy || 0}
              </Typography>
            </CardContent>
          </Card>
        </Grid>
        <Grid item xs={12} sm={6} md={4}>
          <Card>
            <CardContent>
              <Typography color="textSecondary" gutterBottom>
                Warning
              </Typography>
              <Typography variant="h4" color="warning.main">
                {summary?.warning || 0}
              </Typography>
            </CardContent>
          </Card>
        </Grid>
        <Grid item xs={12} sm={6} md={4}>
          <Card>
            <CardContent>
              <Typography color="textSecondary" gutterBottom>
                Down
              </Typography>
              <Typography variant="h4" color="error.main">
                {summary?.down || 0}
              </Typography>
            </CardContent>
          </Card>
        </Grid>
      </Grid>
    </Box>
  )
}
