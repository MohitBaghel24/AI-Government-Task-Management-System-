import { describe, expect, it } from 'vitest';
import { render, screen } from '@testing-library/react';
import PriorityBadge from '../components/PriorityBadge.jsx';

describe('PriorityBadge', () => {
  it('renders priority label uppercased', () => {
    render(<PriorityBadge value="urgent" />);
    expect(screen.getByText('URGENT')).toBeInTheDocument();
  });
});
