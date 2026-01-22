import { useState } from 'react'
import {
  Box,
  Typography,
  Button,
  Dialog,
  DialogTitle,
  DialogContent,
  DialogActions,
  TextField,
} from '@mui/material'
import { Add as AddIcon } from '@mui/icons-material'
import { DateTimePicker } from '@mui/x-date-pickers'
import axios from 'axios'

export default function Conference() {
  const [open, setOpen] = useState(false)
  const [ssidName, setSsidName] = useState('')

  const handleCreateSchedule = async () => {
    try {
      await axios.post('/api/v1/conference/schedules', {
        name: 'Conference SSID',
        ssid_name: ssidName,
        ssid_config: {},
        site_id: 1,
        start_time: new Date(),
        end_time: new Date(Date.now() + 86400000),
      })
      setOpen(false)
    } catch (error) {
      console.error('Failed to create schedule:', error)
    }
  }

  return (
    <Box>
      <Box display="flex" justifyContent="space-between" alignItems="center">
        <Typography variant="h4">Conference Tool</Typography>
        <Button
          variant="contained"
          startIcon={<AddIcon />}
          onClick={() => setOpen(true)}
        >
          Schedule SSID Deployment
        </Button>
      </Box>

      <Dialog open={open} onClose={() => setOpen(false)}>
        <DialogTitle>Schedule SSID Deployment</DialogTitle>
        <DialogContent>
          <TextField
            fullWidth
            label="SSID Name"
            value={ssidName}
            onChange={(e) => setSsidName(e.target.value)}
            sx={{ mt: 2 }}
          />
        </DialogContent>
        <DialogActions>
          <Button onClick={() => setOpen(false)}>Cancel</Button>
          <Button onClick={handleCreateSchedule} variant="contained">
            Schedule
          </Button>
        </DialogActions>
      </Dialog>
    </Box>
  )
}
