export interface RuntimeConfig {
  apiPort: number;
  apiHost: string;
  environment: 'development' | 'production' | 'test';
}

export function readRuntimeConfig(): RuntimeConfig {
  return {
    apiPort: Number(process.env.FINTRA_API_PORT ?? 4000),
    apiHost: process.env.FINTRA_API_HOST ?? '0.0.0.0',
    environment: (process.env.NODE_ENV as RuntimeConfig['environment'] | undefined) ?? 'development',
  };
}