import { useCallback, useEffect, useState } from 'react'
import api from '../api/client'

export type Task = {
  id: string
  title: string
  description?: string | null
  status: 'todo' | 'in_progress' | 'done'
  priority: 'low' | 'medium' | 'high'
  dueDate?: string | null
  tags?: string[]
  createdAt?: string
  updatedAt?: string
}

type CreateTaskInput = Partial<Omit<Task, 'id' | 'createdAt' | 'updatedAt'>>

export function useTasks() {
  const [tasks, setTasks] = useState<Task[]>([])
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)

  const load = useCallback(async () => {
    setLoading(true)
    setError(null)
    try {
      const res = await api.get<Task[]>('/tasks/')
      setTasks(res.data)
    } catch (err) {
      console.error(err)
      setError('Failed to load tasks')
    } finally {
      setLoading(false)
    }
  }, [])

  useEffect(() => {
    void load()
  }, [load])

  const createTask = useCallback(
    async (input: CreateTaskInput) => {
      const res = await api.post<Task>('/tasks/', input)
      setTasks((prev) => [...prev, res.data])
    },
    [],
  )

  const updateTask = useCallback(async (id: string, updates: Partial<Task>) => {
    const res = await api.put<Task>(`/tasks/${id}`, updates)
    setTasks((prev) => prev.map((t) => (t.id === id ? res.data : t)))
  }, [])

  const deleteTask = useCallback(async (id: string) => {
    await api.delete(`/tasks/${id}`)
    setTasks((prev) => prev.filter((t) => t.id !== id))
  }, [])

  return {
    tasks,
    loading,
    error,
    reload: load,
    createTask,
    updateTask,
    deleteTask,
  }
}

