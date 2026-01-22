import { useEffect, useState } from 'react'
import { Box, Typography, CircularProgress } from '@mui/material'
import { DataGrid, GridColDef } from '@mui/x-data-grid'
import axios from 'axios'

export default function Devices() {
  const [devices, setDevices] = useState([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    fetchDevices()
  }, [])

  const fetchDevices = async () => {
    try {
      const response = await axios.get('/api/v1/devices/')
      setDevices(response.data)
    } catch (error) {
      console.error('Failed to fetch devices:', error)
    } finally {
      setLoading(false)
    }
  }

  const columns: GridColDef[] = [
    { field: 'serial_number', headerName: 'Serial Number', width: 150 },
    { field: 'model', headerName: 'Model', width: 150 },
    { field: 'device_type', headerName: 'Type', width: 120 },
    { field: 'ip_address', headerName: 'IP Address', width: 130 },
    { field: 'firmware_version', headerName: 'Firmware', width: 130 },
    { field: 'status', headerName: 'Status', width: 100 },
    { field: 'health_score', headerName: 'Health', width: 100 },
  ]

  return (
    <Box>
      <Typography variant="h4" gutterBottom>
        Device Inventory
      </Typography>
      <Box sx={{ height: 600, width: '100%', mt: 2 }}>
        {loading ? (
          <CircularProgress />
        ) : (
          <DataGrid rows={devices} columns={columns} />
        )}
      </Box>
    </Box>
  )
}
