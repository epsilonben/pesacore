import { useEffect, useState, type ReactNode } from 'react'
import { ChevronLeft, ChevronRight } from 'lucide-react'
import { cn } from '@/lib/cn'

type Props = {
  children: ReactNode[]
  className?: string
  autoMs?: number
  showDots?: boolean
  showArrows?: boolean
  label?: string
}

export function SlideCarousel({
  children,
  className,
  autoMs = 5500,
  showDots = true,
  showArrows = true,
  label = 'Diaporama',
}: Props) {
  const slides = children.filter(Boolean)
  const count = slides.length
  const [index, setIndex] = useState(0)
  const [paused, setPaused] = useState(false)

  useEffect(() => {
    if (count < 2 || paused || autoMs <= 0) return
    const id = window.setInterval(() => {
      setIndex((i) => (i + 1) % count)
    }, autoMs)
    return () => window.clearInterval(id)
  }, [count, paused, autoMs])

  if (count === 0) return null

  const go = (dir: -1 | 1) => setIndex((i) => (i + dir + count) % count)

  return (
    <div
      className={cn('relative', className)}
      role="region"
      aria-roledescription="carousel"
      aria-label={label}
      onMouseEnter={() => setPaused(true)}
      onMouseLeave={() => setPaused(false)}
      onFocusCapture={() => setPaused(true)}
      onBlurCapture={() => setPaused(false)}
    >
      <div className="overflow-hidden">
        <div
          className="flex transition-transform duration-500 ease-out"
          style={{ transform: `translateX(-${index * 100}%)` }}
        >
          {slides.map((slide, i) => (
            <div
              key={i}
              className="w-full shrink-0"
              role="group"
              aria-roledescription="slide"
              aria-label={`${i + 1} / ${count}`}
              aria-hidden={i !== index}
            >
              {slide}
            </div>
          ))}
        </div>
      </div>

      {showArrows && count > 1 && (
        <>
          <button
            type="button"
            onClick={() => go(-1)}
            className="absolute left-2 top-1/2 z-10 flex h-9 w-9 -translate-y-1/2 items-center justify-center rounded-full border border-core-navy/10 bg-white/90 text-core-navy shadow-sm backdrop-blur transition hover:bg-white"
            aria-label="Diapositive précédente"
          >
            <ChevronLeft className="h-4 w-4" />
          </button>
          <button
            type="button"
            onClick={() => go(1)}
            className="absolute right-2 top-1/2 z-10 flex h-9 w-9 -translate-y-1/2 items-center justify-center rounded-full border border-core-navy/10 bg-white/90 text-core-navy shadow-sm backdrop-blur transition hover:bg-white"
            aria-label="Diapositive suivante"
          >
            <ChevronRight className="h-4 w-4" />
          </button>
        </>
      )}

      {showDots && count > 1 && (
        <div className="mt-4 flex items-center justify-center gap-2">
          {slides.map((_, i) => (
            <button
              key={i}
              type="button"
              onClick={() => setIndex(i)}
              className={cn(
                'h-1.5 rounded-full transition-all',
                i === index ? 'w-6 bg-signal-teal' : 'w-1.5 bg-core-navy/20 hover:bg-core-navy/35',
              )}
              aria-label={`Aller à la diapositive ${i + 1}`}
              aria-current={i === index}
            />
          ))}
        </div>
      )}
    </div>
  )
}
