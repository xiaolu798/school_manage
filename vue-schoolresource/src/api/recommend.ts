import request from '@/utils/request'
import { resolveImageUrl } from '@/api/resource'

export interface RecommendedResource {
  id: number;
  name: string;
  category_name: string;
  image: string;
  can_borrow: boolean;
  views: number;
}

// The backend returns a list directly, not nested in a 'data' or 'results' object.
export const getSmartRecommendations = async (): Promise<RecommendedResource[]> => {
  const res = await request<Record<string, unknown>[], Record<string, unknown>[]>({
    url: '/api/recommendations/smart',
    method: 'get'
  })

  return Array.isArray(res)
    ? res.map((item) => {
        const image = resolveImageUrl((item.image_url ?? item.image) as string | undefined)
        return {
          id: Number(item.id ?? 0),
          name: String(item.name ?? ''),
          category_name: String(item.category_name ?? ''),
          image,
          can_borrow: item.can_borrow === true,
          views: typeof item.views === 'number' ? item.views : Number(item.views ?? 0)
        }
      })
    : []
}
