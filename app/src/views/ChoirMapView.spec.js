import { render, screen, waitFor } from '@testing-library/vue'
import { vi } from 'vitest'

import ChoirMapView from './ChoirMapView.vue'

vi.mock('mapbox-gl', () => ({
  default: {},
}))

vi.mock('../services/api', () => ({
  default: {
    get: vi.fn(() => Promise.resolve({ data: [] })),
  },
}))

test('renders token empty state when mapbox is not configured', async () => {
  render(ChoirMapView)

  await waitFor(() => expect(screen.getByText('Mapbox token not configured')).toBeTruthy())
})
