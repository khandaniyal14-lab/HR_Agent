
import React from 'react';

const LoadingSkeleton = ({ type = 'card' }) => {
  if (type === 'stat') {
    return (
      <div className="bg-black/30 backdrop-blur-md border border-red-900/30 rounded-2xl p-6 animate-pulse">
        <div className="h-10 w-10 bg-gray-700 rounded-xl mb-4" />
        <div className="h-8 bg-gray-700 rounded-lg mb-2 w-24" />
        <div className="h-4 bg-gray-700 rounded w-16" />
      </div>
    );
  }

  if (type === 'job') {
    return (
      <div className="bg-black/30 backdrop-blur-md border border-red-900/30 rounded-2xl p-5 animate-pulse">
        <div className="flex justify-between items-start mb-3">
          <div className="h-6 bg-gray-700 rounded-lg w-32" />
          <div className="h-6 bg-gray-700 rounded-lg w-20" />
        </div>
        <div className="h-4 bg-gray-700 rounded mb-2 w-24" />
        <div className="h-4 bg-gray-700 rounded w-32" />
      </div>
    );
  }

  if (type === 'candidate') {
    return (
      <div className="bg-black/30 backdrop-blur-md border border-red-900/30 rounded-2xl p-5 animate-pulse">
        <div className="flex justify-between items-start mb-3">
          <div className="h-6 bg-gray-700 rounded-lg w-40" />
          <div className="h-8 bg-gray-700 rounded-lg w-16" />
        </div>
        <div className="h-4 bg-gray-700 rounded mb-2 w-48" />
        <div className="h-2 bg-gray-700 rounded mb-4 w-full" />
        <div className="flex gap-2">
          <div className="h-8 bg-gray-700 rounded-lg flex-1" />
          <div className="h-8 bg-gray-700 rounded-lg flex-1" />
          <div className="h-8 bg-gray-700 rounded-lg flex-1" />
        </div>
      </div>
    );
  }

  return (
    <div className="bg-black/30 backdrop-blur-md border border-red-900/30 rounded-2xl p-5 animate-pulse">
      <div className="h-4 bg-gray-700 rounded mb-2 w-full" />
      <div className="h-4 bg-gray-700 rounded w-3/4" />
    </div>
  );
};

export default LoadingSkeleton;
