import React from 'react';
import Link from 'next/link';
import { FiCode, FiMenu, FiX } from 'react-icons/fi';

export default function Header() {
  const [isOpen, setIsOpen] = React.useState(false);

  return (
    <header className="bg-secondary border-b border-gray-700 sticky top-0 z-50">
      <nav className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="flex justify-between items-center h-16">
          <Link href="/" className="flex items-center space-x-2 group">
            <FiCode className="w-8 h-8 text-primary group-hover:text-accent transition-colors" />
            <span className="text-xl font-bold gradient-text">Jhonatan Tech Solutions IA</span>
          </Link>

          {/* Desktop Menu */}
          <div className="hidden md:flex space-x-8">
            <Link href="/generate" className="text-gray-300 hover:text-primary transition-colors">
              Generate Code
            </Link>
            <Link href="/analytics" className="text-gray-300 hover:text-primary transition-colors">
              Analytics
            </Link>
            <Link href="/docs" className="text-gray-300 hover:text-primary transition-colors">
              Documentation
            </Link>
            <a
              href="http://localhost:8000/docs"
              target="_blank"
              rel="noopener noreferrer"
              className="text-gray-300 hover:text-primary transition-colors"
            >
              API Docs
            </a>
          </div>

          {/* Mobile Menu Button */}
          <button
            onClick={() => setIsOpen(!isOpen)}
            className="md:hidden text-gray-300 hover:text-primary"
          >
            {isOpen ? <FiX className="w-6 h-6" /> : <FiMenu className="w-6 h-6" />}
          </button>
        </div>

        {/* Mobile Menu */}
        {isOpen && (
          <div className="md:hidden pb-4 space-y-2">
            <Link
              href="/generate"
              className="block text-gray-300 hover:text-primary transition-colors py-2"
            >
              Generate Code
            </Link>
            <Link
              href="/analytics"
              className="block text-gray-300 hover:text-primary transition-colors py-2"
            >
              Analytics
            </Link>
            <Link
              href="/docs"
              className="block text-gray-300 hover:text-primary transition-colors py-2"
            >
              Documentation
            </Link>
          </div>
        )}
      </nav>
    </header>
  );
}
