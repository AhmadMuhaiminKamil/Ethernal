import type { Activity } from '../types'

/** Aktivitas contoh untuk layanan mock dan pratinjau `?state=berjalan`. */
export const SAMPLE_ACTIVITIES: Activity[] = [
  {
    id: 1,
    stage: 1,
    kind: 'system',
    title: 'Prepare the project, install libraries, and run the initial build',
    detail: null,
  },
  { id: 2, stage: 1, kind: 'system', title: 'Build successful', detail: null },
  {
    id: 3,
    stage: 2,
    kind: 'group',
    title: 'Category 4 of 10: Price Manipulation by Buying Tokens',
    detail: null,
  },
  { id: 4, stage: 2, kind: 'act', title: 'Find candidate functions', detail: null },
  {
    id: 5,
    stage: 2,
    kind: 'observe',
    title: 'Tool result received, lines: 1',
    detail: 'src/Pool.sol:42  function getPrice() public view returns (uint256)',
  },
  {
    id: 6,
    stage: 2,
    kind: 'think',
    title: 'LLM reasoning',
    detail:
      'getPrice derives the price from the token balance held by the contract. Anyone can change that balance by sending tokens directly to the contract.\nI need to check whether this value decides how many tokens a user receives.',
  },
  {
    id: 7,
    stage: 2,
    kind: 'act',
    title: 'Read src/Pool.sol, lines 30 to 80',
    detail: null,
  },
]
