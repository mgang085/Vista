import { useState } from 'react'
import {
  Box,
  Typography,
  Card,
  CardContent,
  Grid,
  TextField,
  MenuItem,
  Button,
} from '@mui/material'
import { useTheme } from '../contexts/ThemeContext'
import axios from 'axios'

export default function Settings() {
  const { mode, setMode } = useTheme()

  const handleThemeChange = async (newMode: any) => {
    setMode(newMode)
    try {
      await axios.put('/api/v1/settings/theme', { theme: newMode })
    } catch (error) {
      console.error('Failed to update theme:', error)
    }
  }

  return (
    <Box>
      <Typography variant="h4" gutterBottom>
        Settings
      </Typography>

      <Grid container spacing={3} sx={{ mt: 2 }}>
        <Grid item xs={12} md={6}>
          <Card>
            <CardContent>
              <Typography variant="h6" gutterBottom>
                Theme Settings
              </Typography>
              <TextField
                select
                fullWidth
                label="Theme"
                value={mode}
                onChange={(e) => handleThemeChange(e.target.value)}
                sx={{ mt: 2 }}
              >
                <MenuItem value="light">Light</MenuItem>
                <MenuItem value="dark">Dark</MenuItem>
                <MenuItem value="high-contrast">High Contrast</MenuItem>
                <MenuItem value="colorblind">Colorblind Mode</MenuItem>
              </TextField>
            </CardContent>
          </Card>
        </Grid>

        <Grid item xs={12} md={6}>
          <Card>
            <CardContent>
              <Typography variant="h6" gutterBottom>
                User Profile
              </Typography>
              <Button variant="contained" component="label" sx={{ mt: 2 }}>
                Upload Photo
                <input type="file" hidden accept="image/*" />
              </Button>
            </CardContent>
          </Card>
        </Grid>
      </Grid>
    </Box>
  )
}
