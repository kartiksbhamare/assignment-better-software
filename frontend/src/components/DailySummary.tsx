import { useState } from 'react'
import {
  Alert,
  Box,
  Button,
  Card,
  CardContent,
  CircularProgress,
  List,
  ListItem,
  ListItemText,
  Stack,
  TextField,
  Typography,
} from '@mui/material'
import SummarizeIcon from '@mui/icons-material/Summarize'
import api from '../api/client'
import type { Task } from '../hooks/useTasks'

type Props = {
  tasks: Task[]
}

type SummaryResponse = {
  summary: string
  insights: string[]
  nextSteps: string[]
}

export function DailySummary({ tasks }: Props) {
  const [notes, setNotes] = useState('')
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const [result, setResult] = useState<SummaryResponse | null>(null)

  const completed = tasks.filter((t) => t.status === 'done')

  const handleGenerate = async () => {
    if (completed.length === 0 && !notes.trim()) return
    setLoading(true)
    setError(null)
    try {
      const res = await api.post<SummaryResponse>('/ai/day-summary', {
        completedTasks: completed,
        notes,
      })
      setResult(res.data)
    } catch (err) {
      console.error(err)
      setError('Failed to generate summary')
    } finally {
      setLoading(false)
    }
  }

  return (
    <Card variant="outlined">
      <CardContent>
        <Stack spacing={1.5}>
          <Typography variant="h6" sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
            <SummarizeIcon fontSize="small" />
            Daily summary
          </Typography>
          <Typography variant="body2" color="text.secondary">
            At the end of your day, jot a few notes and generate a short AI summary plus ideas for
            tomorrow.
          </Typography>
          <TextField
            label="Reflection notes"
            multiline
            minRows={3}
            value={notes}
            onChange={(e) => setNotes(e.target.value)}
          />
          <Button
            variant="outlined"
            startIcon={<SummarizeIcon />}
            onClick={handleGenerate}
            disabled={loading}
          >
            Generate summary
          </Button>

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

          {result && (
            <Box>
              <Typography variant="subtitle1" sx={{ fontWeight: 600 }}>
                Summary
              </Typography>
              <Typography variant="body2" sx={{ mb: 1 }}>
                {result.summary}
              </Typography>
              {result.insights.length > 0 && (
                <>
                  <Typography variant="subtitle2">Insights</Typography>
                  <List dense>
                    {result.insights.map((i, idx) => (
                      <ListItem key={idx}>
                        <ListItemText primary={i} />
                      </ListItem>
                    ))}
                  </List>
                </>
              )}
              {result.nextSteps.length > 0 && (
                <>
                  <Typography variant="subtitle2">Next steps</Typography>
                  <List dense>
                    {result.nextSteps.map((s, idx) => (
                      <ListItem key={idx}>
                        <ListItemText primary={s} />
                      </ListItem>
                    ))}
                  </List>
                </>
              )}
            </Box>
          )}
        </Stack>
      </CardContent>
    </Card>
  )
}

