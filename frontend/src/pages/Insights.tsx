import { useEffect, useState } from 'react'
import { Box, Typography, Card, CardContent, Grid, Chip } from '@mui/material'
import axios from 'axios'

export default function Insights() {
  const [tokenStatus, setTokenStatus] = useState<any[]>([])

  useEffect(() => {
    fetchInsights()
  }, [])

  const fetchInsights = async () => {
    try {
      const response = await axios.get('/api/v1/insights/api-health')
      setTokenStatus(response.data.token_status || [])
    } catch (error) {
      console.error('Failed to fetch insights:', error)
    }
  }

  return (
    <Box>
      <Typography variant="h4" gutterBottom>
        Operational Insights
      </Typography>

      <Grid container spacing={3} sx={{ mt: 2 }}>
        <Grid item xs={12}>
          <Card>
            <CardContent>
              <Typography variant="h6" gutterBottom>
                API Token Status
              </Typography>
              {tokenStatus.map((token, index) => (
                <Box key={index} sx={{ mt: 2 }}>
                  <Typography variant="body1">{token.customer_name}</Typography>
                  <Typography variant="body2" color="textSecondary">
                    Expires: {new Date(token.expires_at).toLocaleString()}
                  </Typography>
                  <Chip
                    label={token.is_expired ? 'Expired' : 'Active'}
                    color={token.is_expired ? 'error' : 'success'}
                    size="small"
                    sx={{ mt: 1 }}
                  />
                </Box>
              ))}
            </CardContent>
          </Card>
        </Grid>
      </Grid>
    </Box>
  )
}
