import type { Metadata } from 'next'
import './globals.css'
import ToastContainer from '@/components/common/Toast'

export const metadata: Metadata = {
  title: '무역 실무 시뮬레이터',
  description: '한국 무역업계 실무 업무플로우를 직접 경험하는 시뮬레이터',
}

export default function RootLayout({
  children,
}: {
  children: React.ReactNode
}) {
  return (
    <html lang="ko">
      <body>
        {children}
        <ToastContainer />
      </body>
    </html>
  )
}
