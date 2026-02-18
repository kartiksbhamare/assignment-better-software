import { render, screen } from '@testing-library/react'
import { describe, it, expect } from 'vitest'
import { TaskBoard } from './TaskBoard'
import type { Task } from '../hooks/useTasks'

const tasks: Task[] = [
  {
    id: '1',
    title: 'Sample task',
    description: 'Test',
    status: 'todo',
    priority: 'medium',
    tags: [],
  },
]

describe('TaskBoard', () => {
  it('renders tasks grouped by status', () => {
    render(
      <TaskBoard
        tasks={tasks}
        loading={false}
        error={null}
        onCreate={async () => {}}
        onUpdate={async () => {}}
        onDelete={async () => {}}
      />,
    )

    expect(screen.getByText('Tasks')).toBeInTheDocument()
    expect(screen.getByText('Sample task')).toBeInTheDocument()
  })
})

