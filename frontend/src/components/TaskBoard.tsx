import {
  Alert,
  Box,
  Button,
  Card,
  CardContent,
  CircularProgress,
  Divider,
  Stack,
  Typography,
} from '@mui/material'
import AddIcon from '@mui/icons-material/Add'
import { useState } from 'react'
import type { Task } from '../hooks/useTasks'
import { TaskEditor } from './TaskEditor'

type Props = {
  tasks: Task[]
  loading: boolean
  error: string | null
  onCreate: (input: Partial<Task>) => Promise<void> | void
  onUpdate: (id: string, updates: Partial<Task>) => Promise<void> | void
  onDelete: (id: string) => Promise<void> | void
}

const columns: { key: Task['status']; label: string }[] = [
  { key: 'todo', label: 'Today' },
  { key: 'in_progress', label: 'In Progress' },
  { key: 'done', label: 'Done' },
]

export function TaskBoard({ tasks, loading, error, onCreate, onUpdate, onDelete }: Props) {
  const [editorOpen, setEditorOpen] = useState(false)

  return (
    <Box>
      <Stack direction="row" justifyContent="space-between" alignItems="center" mb={2}>
        <Typography variant="h5">Tasks</Typography>
        <Button
          variant="contained"
          startIcon={<AddIcon />}
          onClick={() => setEditorOpen(true)}
        >
          New task
        </Button>
      </Stack>

      {loading && (
        <Box sx={{ display: 'flex', justifyContent: 'center', py: 4 }}>
          <CircularProgress />
        </Box>
      )}

      {error && (
        <Alert severity="error" sx={{ mb: 2 }}>
          {error}
        </Alert>
      )}

      <Stack direction="row" spacing={2} alignItems="stretch">
        {columns.map((col) => {
          const colTasks = tasks.filter((t) => t.status === col.key)
          return (
            <Box
              key={col.key}
              sx={{
                flex: 1,
                minWidth: 0,
                backgroundColor: '#f9fafb',
                borderRadius: 2,
                p: 1.5,
              }}
            >
              <Typography variant="subtitle1" sx={{ fontWeight: 600, mb: 1 }}>
                {col.label}
              </Typography>
              <Divider sx={{ mb: 1 }} />
              <Stack spacing={1.5}>
                {colTasks.map((task) => (
                  <Card key={task.id} variant="outlined" sx={{ cursor: 'pointer' }}>
                    <CardContent>
                      <Typography variant="subtitle1" sx={{ fontWeight: 600 }}>
                        {task.title}
                      </Typography>
                      {task.description && (
                        <Typography
                          variant="body2"
                          color="text.secondary"
                          sx={{ mt: 0.5, whiteSpace: 'pre-line' }}
                        >
                          {task.description}
                        </Typography>
                      )}
                      <Stack direction="row" spacing={1} mt={1.5}>
                        <Button
                          size="small"
                          variant="text"
                          onClick={() =>
                            onUpdate(task.id, {
                              status:
                                task.status === 'todo'
                                  ? 'in_progress'
                                  : task.status === 'in_progress'
                                    ? 'done'
                                    : 'todo',
                            })
                          }
                        >
                          {task.status === 'done' ? 'Restart' : 'Next stage'}
                        </Button>
                        <Button
                          size="small"
                          color="error"
                          variant="text"
                          onClick={() => onDelete(task.id)}
                        >
                          Delete
                        </Button>
                      </Stack>
                    </CardContent>
                  </Card>
                ))}
                {colTasks.length === 0 && (
                  <Typography variant="body2" color="text.disabled" sx={{ py: 1 }}>
                    No tasks here yet.
                  </Typography>
                )}
              </Stack>
            </Box>
          )
        })}
      </Stack>

      <TaskEditor
        open={editorOpen}
        onClose={() => setEditorOpen(false)}
        onSave={async (values) => {
          await onCreate(values)
          setEditorOpen(false)
        }}
      />
    </Box>
  )
}

