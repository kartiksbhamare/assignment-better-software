import { CssBaseline, ThemeProvider, createTheme } from '@mui/material'
import Box from '@mui/material/Box'
import AppBar from '@mui/material/AppBar'
import Toolbar from '@mui/material/Toolbar'
import Typography from '@mui/material/Typography'
import Container from '@mui/material/Container'

import { TaskBoard } from './components/TaskBoard'
import { AIAssistantPanel } from './components/AIAssistantPanel'
import { DailySummary } from './components/DailySummary'
import { useTasks } from './hooks/useTasks'

const theme = createTheme({
  palette: {
    mode: 'light',
    primary: {
      main: '#2563eb',
    },
    secondary: {
      main: '#6366f1',
    },
    background: {
      default: '#f3f4f6',
    },
  },
})

function App() {
  const {
    tasks,
    loading,
    error,
    createTask,
    updateTask,
    deleteTask,
    reload,
  } = useTasks()

  return (
    <ThemeProvider theme={theme}>
      <CssBaseline />
      <Box sx={{ display: 'flex', flexDirection: 'column', minHeight: '100vh' }}>
        <AppBar position="static" elevation={1}>
          <Toolbar>
            <Typography variant="h6" sx={{ flexGrow: 1 }}>
              FocusFlow AI
            </Typography>
          </Toolbar>
        </AppBar>
        <Container maxWidth="xl" sx={{ flex: 1, py: 3 }}>
          <Box sx={{ display: 'flex', gap: 3, height: '100%' }}>
            <Box sx={{ flex: 2, minWidth: 0 }}>
              <TaskBoard
                tasks={tasks}
                loading={loading}
                error={error}
                onCreate={createTask}
                onUpdate={updateTask}
                onDelete={deleteTask}
              />
            </Box>
            <Box sx={{ flex: 1, display: 'flex', flexDirection: 'column', gap: 3 }}>
              <AIAssistantPanel onApplySuggestions={reload} />
              <DailySummary tasks={tasks} />
            </Box>
          </Box>
        </Container>
      </Box>
    </ThemeProvider>
  )
}

export default App
