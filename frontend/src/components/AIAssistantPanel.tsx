import { useState } from 'react'
import {
  Alert,
  Box,
  Button,
  Card,
  CardContent,
  CircularProgress,
  Stack,
  TextField,
  Typography,
} from '@mui/material'
import AutoAwesomeIcon from '@mui/icons-material/AutoAwesome'
import api from '../api/client'

type Props = {
  onApplySuggestions: () => void
}

type SuggestedTask = {
  title: string
  description?: string
  priority?: string
  estimatedDurationMinutes?: number
}

export function AIAssistantPanel({ onApplySuggestions }: Props) {
  const [input, setInput] = useState('')
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const [suggestions, setSuggestions] = useState<SuggestedTask[]>([])

  const handleAsk = async () => {
    if (!input.trim()) return
    setLoading(true)
    setError(null)
    try {
      const res = await api.post<{ suggestedTasks: SuggestedTask[] }>('/ai/task-breakdown', {
        goal: input,
      })
      setSuggestions(res.data.suggestedTasks)
    } catch (err) {
      console.error(err)
      setError('AI request failed')
    } finally {
      setLoading(false)
    }
  }

  const handleAddAll = async () => {
    if (suggestions.length === 0) return
    try {
      await Promise.all(
        suggestions.map((s) =>
          api.post('/tasks/', {
            title: s.title,
            description: s.description,
            priority:
              s.priority === 'high' || s.priority === 'low' || s.priority === 'medium'
                ? s.priority
                : 'medium',
          }),
        ),
      )
      onApplySuggestions()
    } catch (err) {
      console.error(err)
      setError('Failed to create tasks from suggestions')
    }
  }

  return (
    <Card variant="outlined">
      <CardContent>
        <Stack spacing={1.5}>
          <Typography variant="h6" sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
            <AutoAwesomeIcon fontSize="small" />
            AI assistant
          </Typography>
          <Typography variant="body2" color="text.secondary">
            Describe what you want to work on. The AI will propose concrete tasks you can add to
            your board.
          </Typography>
          <TextField
            label="Goal or focus area"
            multiline
            minRows={3}
            value={input}
            onChange={(e) => setInput(e.target.value)}
          />
          <Stack direction="row" spacing={1} justifyContent="flex-end">
            <Button
              variant="contained"
              startIcon={<AutoAwesomeIcon />}
              onClick={handleAsk}
              disabled={loading}
            >
              Ask AI
            </Button>
          </Stack>

          {loading && (
            <Box sx={{ display: 'flex', justifyContent: 'center', py: 2 }}>
              <CircularProgress size={24} />
            </Box>
          )}

          {error && (
            <Alert severity="error">
              {error}
            </Alert>
          )}

          {suggestions.length > 0 && (
            <Box>
              <Stack direction="row" justifyContent="space-between" alignItems="center" mb={1}>
                <Typography variant="subtitle1">Suggested tasks</Typography>
                <Button size="small" onClick={handleAddAll}>
                  Add all to board
                </Button>
              </Stack>
              <Stack spacing={1}>
                {suggestions.map((s, idx) => (
                  <Box
                    key={idx}
                    sx={{
                      borderRadius: 1,
                      border: '1px solid',
                      borderColor: 'divider',
                      p: 1,
                    }}
                  >
                    <Typography variant="body2" sx={{ fontWeight: 600 }}>
                      {s.title}
                    </Typography>
                    {s.description && (
                      <Typography variant="body2" color="text.secondary">
                        {s.description}
                      </Typography>
                    )}
                  </Box>
                ))}
              </Stack>
            </Box>
          )}
        </Stack>
      </CardContent>
    </Card>
  )
}

