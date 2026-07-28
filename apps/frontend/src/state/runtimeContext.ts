import { createContext, useContext } from 'react'
import type { Dispatch } from 'react'

import type { RuntimeAction, RuntimeState } from './model'

interface RuntimeStore {
  state: RuntimeState
  dispatch: Dispatch<RuntimeAction>
}

export const RuntimeStoreContext = createContext<RuntimeStore | undefined>(undefined)

export const useRuntimeStore = (): RuntimeStore => {
  const context = useContext(RuntimeStoreContext)
  if (!context) {
    throw new Error('useRuntimeStore must be used within RuntimeStoreProvider')
  }
  return context
}
