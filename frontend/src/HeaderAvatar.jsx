import React, { useState } from 'react';

export default function HeaderAvatar() {
  const [unavailable, setUnavailable] = useState(false);

  return <span className="avatar">
    {unavailable
      ? <span aria-label="Hardware History Explorer">H</span>
      : <img src={`${import.meta.env.BASE_URL}branding/avatar.png`}
        alt="Avatar RAM" width="40" height="40"
        onError={() => setUnavailable(true)} />}
  </span>;
}
