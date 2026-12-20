import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import { api } from "../lib/api";

export function useConversationsQuery(enabled = true) {
  return useQuery({
    queryKey: ["conversations"],
    queryFn: api.getConversations,
    enabled,
  });
}

export function useConversationQuery(id) {
  return useQuery({
    queryKey: ["conversation", id],
    queryFn: () => api.getConversation(id),
    enabled: Boolean(id),
  });
}

export function useDeleteConversationMutation() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: (id) => api.deleteConversation(id),
    onSuccess: (_, id) => {
      qc.invalidateQueries({ queryKey: ["conversations"] });
      qc.removeQueries({ queryKey: ["conversation", id] });
    },
  });
}
