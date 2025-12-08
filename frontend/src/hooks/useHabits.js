import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { habitService } from '../services/habitService'

export function useHabits() {
  return useQuery({
    queryKey: ['habits'],
    queryFn: habitService.getHabits,
  })
}

export function useHabit(id) {
  return useQuery({
    queryKey: ['habits', id],
    queryFn: () => habitService.getHabit(id),
    enabled: !!id,
  })
}

export function useCreateHabit() {
  const queryClient = useQueryClient()

  return useMutation({
    mutationFn: habitService.createHabit,
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['habits'] })
    },
  })
}

export function useUpdateHabit() {
  const queryClient = useQueryClient()

  return useMutation({
    mutationFn: ({ id, data }) => habitService.updateHabit(id, data),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['habits'] })
    },
  })
}

export function useDeleteHabit() {
  const queryClient = useQueryClient()

  return useMutation({
    mutationFn: habitService.deleteHabit,
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['habits'] })
    },
  })
}
