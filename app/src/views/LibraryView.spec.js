import { render, screen, waitFor } from '@testing-library/vue'
import { reactive } from 'vue'
import { vi } from 'vitest'

import LibraryView from './LibraryView.vue'

const route = reactive({
  query: { recording_status: 'needed' },
})

const routerReplace = vi.fn()

vi.mock('vue-router', () => ({
  RouterLink: {
    props: ['to'],
    template: '<a :href="to"><slot /></a>',
  },
  useRoute: () => route,
  useRouter: () => ({ replace: routerReplace }),
}))

vi.mock('../services/api', () => ({
  default: {
    get: vi.fn((url) => {
      if (url === '/core/hymnals') {
        return Promise.resolve({
          data: [{ uuid: 'h1', name: 'The Hymnal 1982' }],
        })
      }
      return Promise.resolve({
        data: {
          items: [
            {
              uuid: 'song-1',
              name: 'Come, Thou Fount',
              display_number: '12',
              hymnal: { name: 'The Hymnal 1982' },
              recording_status: 'needed',
              approved_recording_count: 0,
              pending_recording_count: 0,
              active_claim_count: 0,
              has_score: true,
              has_organ: false,
              has_lyrics: true,
              tune: { tune_name: 'Nettleton' },
            },
          ],
          pagination: { total: 1, page: 1, page_size: 24 },
        },
      })
    }),
  },
}))

test('renders explorer results from query-driven filters', async () => {
  render(LibraryView)

  await waitFor(() => expect(screen.getByText('1 hymns found')).toBeTruthy())

  expect(screen.getByText('Status: needed')).toBeTruthy()
  expect(screen.getByText('Come, Thou Fount')).toBeTruthy()
})
