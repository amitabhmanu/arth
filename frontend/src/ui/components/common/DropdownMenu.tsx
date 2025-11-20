import React, { useState, useRef, useEffect } from 'react';
import './DropdownMenu.css';

export interface DropdownMenuItem {
  label: string;
  onClick: () => void;
  icon?: string | React.ComponentType<{ className?: string }>;
}

export interface DropdownMenuGroup {
  type: 'group';
  label: string;
  items: Array<{
    label: string;
    path: string;
    icon: React.ComponentType<{ className?: string }>;
    tooltip: string;
    onClick?: () => void;
  }>;
}

export interface DropdownMenuProps {
  trigger: React.ReactNode;
  items?: DropdownMenuItem[];
  groups?: DropdownMenuGroup[];
  align?: 'left' | 'right';
  className?: string;
}

export function DropdownMenu({ trigger, items, groups, align = 'right', className = '' }: DropdownMenuProps) {
  const [isOpen, setIsOpen] = useState(false);
  const dropdownRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    const handleClickOutside = (event: MouseEvent) => {
      if (dropdownRef.current && !dropdownRef.current.contains(event.target as Node)) {
        setIsOpen(false);
      }
    };

    if (isOpen) {
      document.addEventListener('mousedown', handleClickOutside);
    }

    return () => {
      document.removeEventListener('mousedown', handleClickOutside);
    };
  }, [isOpen]);

  const handleItemClick = (e: React.MouseEvent, onClick: () => void) => {
    e.preventDefault();
    e.stopPropagation();
    onClick();
    setIsOpen(false);
  };

  const handleTriggerClick = (e: React.MouseEvent) => {
    e.preventDefault();
    e.stopPropagation();
    setIsOpen(!isOpen);
  };

  return (
    <div className={`dropdown-menu ${className}`} ref={dropdownRef}>
      <div
        onClick={handleTriggerClick}
        className="dropdown-menu__trigger"
        role="button"
        tabIndex={0}
        aria-expanded={isOpen}
        aria-haspopup="true"
        onKeyDown={(e) => {
          if (e.key === 'Enter' || e.key === ' ') {
            e.preventDefault();
            setIsOpen(!isOpen);
          }
        }}
      >
        {trigger}
      </div>
      {isOpen && (
        <div className={`dropdown-menu__content dropdown-menu__content--${align}`}>
          {groups && groups.map((group, groupIndex) => (
            <div key={groupIndex}>
              {groupIndex > 0 && <div className="dropdown-menu__separator" />}
              <div className="dropdown-menu__group-header">{group.label}</div>
              {group.items.map((item, itemIndex) => {
                const IconComponent = item.icon;
                const handleClick = item.onClick || (() => {});
                return (
                  <button
                    key={itemIndex}
                    type="button"
                    onClick={(e) => handleItemClick(e, handleClick)}
                    className="dropdown-menu__item"
                    title={item.tooltip}
                  >
                    {IconComponent && <IconComponent className="dropdown-menu__icon" />}
                    <span>{item.label}</span>
                  </button>
                );
              })}
            </div>
          ))}
          {items && items.map((item, index) => {
            const IconComponent = typeof item.icon === 'function' ? item.icon : null;
            const iconString = typeof item.icon === 'string' ? item.icon : null;
            
            return (
              <button
                key={index}
                type="button"
                onClick={(e) => handleItemClick(e, item.onClick)}
                className="dropdown-menu__item"
              >
                {IconComponent && <IconComponent className="dropdown-menu__icon" />}
                {iconString && <span className="dropdown-menu__icon">{iconString}</span>}
                <span>{item.label}</span>
              </button>
            );
          })}
        </div>
      )}
    </div>
  );
}

