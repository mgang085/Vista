import { useEffect, useState } from 'react'
import { Box, Typography, Card, CardContent, Grid, LinearProgress, Chip } from '@mui/material'
import axios from 'axios'

export default function Firmware() {
  const [compliance, setCompliance] = useState<any[]>([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    fetchCompliance()
  }, [])

  const fetchCompliance = async () => {
    try {
      const response = await axios.get('/api/v1/firmware/compliance')
      setCompliance(response.data)
    } catch (error) {
      console.error('Failed to fetch firmware compliance:', error)
    } finally {
      setLoading(false)
    }
  }

  return (
    <Box>
      <Typography variant="h4" gutterBottom>
        Firmware Compliance
      </Typography>
      <Grid container spacing={3} sx={{ mt: 2 }}>
        {compliance.map((report) => (
          <Grid item xs={12} md={4} key={report.device_type}>
            <Card>
              <CardContent>
                <Typography variant="h6" gutterBottom>
                  {report.device_type.toUpperCase()}
                </Typography>
                <Typography variant="body2" color="textSecondary">
                  Total Devices: {report.total_devices}
                </Typography>
                <Typography variant="body2" color="textSecondary">
                  Compliant: {report.compliant_devices}
                </Typography>
                <Box sx={{ mt: 2 }}>
                  <LinearProgress
                    variant="determinate"
                    value={report.compliance_percentage}
                    sx={{ height: 10, borderRadius: 5 }}
                  />
                  <Typography variant="body2" sx={{ mt: 1 }}>
                    {report.compliance_percentage.toFixed(1)}% Compliant
                  </Typography>
                </Box>
              </CardContent>
            </Card>
          </Grid>
        ))}
      </Grid>
    </Box>
  )
}
