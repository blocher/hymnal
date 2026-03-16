import { render, screen, waitFor } from '@testing-library/vue'
import { vi } from 'vitest'

import HymnDetailView from './HymnDetailView.vue'

vi.mock('vue-router', () => ({
  useRoute: () => ({ params: { id: 'hymn-1' }, fullPath: '/hymns/hymn-1' }),
  useRouter: () => ({ push: vi.fn() }),
}))

vi.mock('../services/auth', () => ({
  authState: {
    isAuthenticated: false,
    user: null,
  },
}))

vi.mock('../services/api', () => ({
  default: {
    get: vi.fn((url) => {
      if (url === '/core/hymns/hymn-1') {
        return Promise.resolve({
          data: {
            uuid: 'hymn-1',
            name: 'Holy God, We Praise Thy Name',
            hymnal: { name: 'The Hymnal 1940' },
            display_number: '366',
            recording_status: 'needed',
            approved_recording_count: 0,
            pending_recording_count: 0,
            active_claim_count: 0,
            can_claim: false,
            can_upload: false,
            score: null,
            organ_music: null,
            raw_lyrics: '',
            text_information: {},
            tune_information: {},
            text_copyrighted: true,
            music_copyrighted: false,
            verses: [],
            recordings: [],
          },
        })
      }
      return Promise.resolve({ data: { choirs: [] } })
    }),
    post: vi.fn(),
  },
}))

test('shows upload warning when hymn cannot be uploaded', async () => {
  render(HymnDetailView)

  await waitFor(() => expect(screen.getByText('Holy God, We Praise Thy Name')).toBeTruthy())

  expect(
    screen.getByText(/Uploads are currently unavailable for this hymn’s copyright status/i),
  ).toBeTruthy()
})
