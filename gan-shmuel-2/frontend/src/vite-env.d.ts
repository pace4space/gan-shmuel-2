/// <reference types="vite/client" />

interface ImportMetaEnv {
  readonly VITE_WEIGHT_API_URL: string
  readonly VITE_BILLING_API_URL: string
}

interface ImportMeta {
  readonly env: ImportMetaEnv
}