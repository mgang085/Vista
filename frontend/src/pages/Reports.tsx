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
  MenuItem,
} from '@mui/material'
import { Add as AddIcon } from '@mui/icons-material'
import axios from 'axios'

export default function Reports() {
  const [open, setOpen] = useState(false)
  const [reportType, setReportType] = useState('dashboard')
  const [format, setFormat] = useState('pdf')

  const handleCreateReport = async () => {
    try {
      await axios.post('/api/v1/reports/', {
        name: 'New Report',
        report_type: reportType,
        format: format,
      })
      setOpen(false)
    } catch (error) {
      console.error('Failed to create report:', error)
    }
  }

  return (
    <Box>
      <Box display="flex" justifyContent="space-between" alignItems="center">
        <Typography variant="h4">Reports</Typography>
        <Button
          variant="contained"
          startIcon={<AddIcon />}
          onClick={() => setOpen(true)}
        >
          Create Report
        </Button>
      </Box>

      <Dialog open={open} onClose={() => setOpen(false)}>
        <DialogTitle>Create New Report</DialogTitle>
        <DialogContent>
          <TextField
            select
            fullWidth
            label="Report Type"
            value={reportType}
            onChange={(e) => setReportType(e.target.value)}
            sx={{ mt: 2 }}
          >
            <MenuItem value="dashboard">Dashboard</MenuItem>
            <MenuItem value="inventory">Inventory</MenuItem>
            <MenuItem value="firmware">Firmware Compliance</MenuItem>
          </TextField>
          <TextField
            select
            fullWidth
            label="Format"
            value={format}
            onChange={(e) => setFormat(e.target.value)}
            sx={{ mt: 2 }}
          >
            <MenuItem value="pdf">PDF</MenuItem>
            <MenuItem value="csv">CSV</MenuItem>
          </TextField>
        </DialogContent>
        <DialogActions>
          <Button onClick={() => setOpen(false)}>Cancel</Button>
          <Button onClick={handleCreateReport} variant="contained">
            Create
          </Button>
        </DialogActions>
      </Dialog>
    </Box>
  )
}
