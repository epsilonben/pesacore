import React, { useState } from 'react';
import { Popover, Transition } from '@headlessui/react';
import { Calendar, X } from 'lucide-react';
import { format, addMonths, subMonths, startOfMonth, endOfMonth, eachDayOfInterval, isSameMonth, isSameDay, isToday } from 'date-fns';
import { fr } from 'date-fns/locale';
import { cn } from '../../utils/cn';

export interface DatePickerProps {
  value?: Date;
  onChange: (date: Date | null) => void;
  placeholder?: string;
  className?: string;
  disabled?: boolean;
  minDate?: Date;
  maxDate?: Date;
  showClearButton?: boolean;
}

const DatePicker: React.FC<DatePickerProps> = ({
  value,
  onChange,
  placeholder = 'Sélectionner une date',
  className,
  disabled = false,
  minDate,
  maxDate,
  showClearButton = true
}) => {
  const [currentMonth, setCurrentMonth] = useState(value || new Date());

  const nextMonth = () => setCurrentMonth(addMonths(currentMonth, 1));
  const prevMonth = () => setCurrentMonth(subMonths(currentMonth, 1));

  const days = eachDayOfInterval({
    start: startOfMonth(currentMonth),
    end: endOfMonth(currentMonth)
  });

  const isDateDisabled = (date: Date) => {
    if (minDate && date < minDate) return true;
    if (maxDate && date > maxDate) return true;
    return false;
  };

  const handleDateSelect = (date: Date) => {
    if (!isDateDisabled(date)) {
      onChange(date);
    }
  };

  const clearDate = () => {
    onChange(null);
  };

  const formatDisplayDate = (date: Date) => {
    return format(date, 'dd/MM/yyyy', { locale: fr });
  };

  return (
    <Popover className="relative">
      {({ open }) => (
        <>
          <Popover.Button
            disabled={disabled}
            className={cn(
              'flex w-full items-center justify-between rounded-lg border px-3 py-2 text-sm',
              'focus:ring-2 focus:ring-primary/40 focus:border-primary',
              'disabled:bg-gray-50 disabled:text-gray-500 disabled:cursor-not-allowed',
              open
                ? 'border-primary ring-2 ring-primary/40'
                : 'border-gray-300 hover:border-gray-400',
              className
            )}
          >
            <span className={value ? 'text-gray-900' : 'text-gray-500'}>
              {value ? formatDisplayDate(value) : placeholder}
            </span>
            <div className="flex items-center gap-2">
              {showClearButton && value && (
                <button
                  type="button"
                  onClick={(e) => {
                    e.stopPropagation();
                    clearDate();
                  }}
                  className="rounded p-1 text-gray-400 hover:text-gray-600 hover:bg-gray-100"
                >
                  <X className="h-4 w-4" />
                </button>
              )}
              <Calendar className="h-4 w-4 text-gray-400" />
            </div>
          </Popover.Button>

          <Transition
            enter="transition ease-out duration-200"
            enterFrom="opacity-0 translate-y-1"
            enterTo="opacity-100 translate-y-0"
            leave="transition ease-in duration-150"
            leaveFrom="opacity-100 translate-y-0"
            leaveTo="opacity-0 translate-y-1"
          >
            <Popover.Panel className="absolute z-50 mt-2 w-80 transform">
              <div className="overflow-hidden rounded-2xl bg-white shadow-xl ring-1 ring-black ring-opacity-5">
                {/* Header du calendrier */}
                <div className="flex items-center justify-between p-4 border-b">
                  <button
                    type="button"
                    onClick={prevMonth}
                    className="rounded-lg p-2 text-gray-400 hover:text-gray-600 hover:bg-gray-100"
                  >
                    <svg className="h-5 w-5" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M15 19l-7-7 7-7" />
                    </svg>
                  </button>
                  
                  <h3 className="text-lg font-semibold text-gray-900">
                    {format(currentMonth, 'MMMM yyyy', { locale: fr })}
                  </h3>
                  
                  <button
                    type="button"
                    onClick={nextMonth}
                    className="rounded-lg p-2 text-gray-400 hover:text-gray-600 hover:bg-gray-100"
                  >
                    <svg className="h-5 w-5" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 5l7 7-7 7" />
                    </svg>
                  </button>
                </div>

                {/* Jours de la semaine */}
                <div className="grid grid-cols-7 gap-px bg-gray-200">
                  {['Dim', 'Lun', 'Mar', 'Mer', 'Jeu', 'Ven', 'Sam'].map((day) => (
                    <div key={day} className="bg-gray-50 px-3 py-2 text-center text-xs font-medium text-gray-500">
                      {day}
                    </div>
                  ))}
                </div>

                {/* Grille des jours */}
                <div className="grid grid-cols-7 gap-px bg-gray-200">
                  {days.map((day, dayIdx) => {
                    const isCurrentMonth = isSameMonth(day, currentMonth);
                    const isSelected = value && isSameDay(day, value);
                    const isCurrentDay = isToday(day);
                    const isDisabled = isDateDisabled(day);

                    return (
                      <button
                        key={dayIdx}
                        type="button"
                        onClick={() => handleDateSelect(day)}
                        disabled={isDisabled}
                        className={cn(
                          'relative px-3 py-2 text-sm transition-colors',
                          'hover:bg-gray-100 focus:bg-gray-100 focus:outline-none',
                          'disabled:cursor-not-allowed disabled:opacity-50',
                          isCurrentMonth ? 'text-gray-900' : 'text-gray-400',
                          isSelected && 'bg-primary-600 text-white hover:bg-primary-700',
                          isCurrentDay && !isSelected && 'bg-primary-100 text-primary-700',
                          isDisabled && 'text-gray-300 hover:bg-transparent'
                        )}
                      >
                        <time dateTime={format(day, 'yyyy-MM-dd')}>
                          {format(day, 'd')}
                        </time>
                      </button>
                    );
                  })}
                </div>

                {/* Actions rapides */}
                <div className="border-t p-4">
                  <div className="flex gap-2">
                    <button
                      type="button"
                      onClick={() => handleDateSelect(new Date())}
                      className="flex-1 rounded-lg bg-primary-600 px-3 py-2 text-sm font-medium text-white hover:bg-primary-700"
                    >
                      Aujourd'hui
                    </button>
                    {showClearButton && value && (
                      <button
                        type="button"
                        onClick={clearDate}
                        className="rounded-lg border border-gray-300 px-3 py-2 text-sm font-medium text-gray-700 hover:bg-gray-50"
                      >
                        Effacer
                      </button>
                    )}
                  </div>
                </div>
              </div>
            </Popover.Panel>
          </Transition>
        </>
      )}
    </Popover>
  );
};

export default DatePicker;
