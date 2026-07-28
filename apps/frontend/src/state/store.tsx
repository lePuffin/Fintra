import { useMemo, useReducer } from 'react'
import type { ReactNode } from 'react'

import { initialRuntimeState, runtimeReducer } from './model'
import { RuntimeStoreContext } from './runtimeContext'

export const RuntimeStoreProvider = ({ children }: { children: ReactNode }) => {
  const [state, dispatch] = useReducer(runtimeReducer, initialRuntimeState)
  const value = useMemo(() => ({ state, dispatch }), [state])
  return <RuntimeStoreContext.Provider value={value}>{children}</RuntimeStoreContext.Provider>
}
