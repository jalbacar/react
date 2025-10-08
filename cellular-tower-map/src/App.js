import React from 'react';
import { GoogleMap, useJsApiLoader, Marker, InfoWindow } from '@react-google-maps/api';
import './App.css';

const containerStyle = {
  width: '100%',
  height: '100vh'
};

const center = {
  lat: 40.7128,
  lng: -74.0060
};

function App() {
  const { isLoaded, loadError } = useJsApiLoader({
    id: 'google-map-script',
    googleMapsApiKey: process.env.REACT_APP_GOOGLE_MAPS_API_KEY
  });

  const onLoad = React.useCallback(function callback(map) {
    // We can use this to store a reference to the map if needed
  }, []);

  const onUnmount = React.useCallback(function callback(map) {
    // We can use this to clean up when map is removed
  }, []);

  // Get marker color based on tower status
  const getMarkerColor = React.useCallback((status) => {
    switch(status) {
      case 'operational':
        return '#00ff00'; // Green
      case 'warning':
        return '#ffff00'; // Yellow
      case 'offline':
        return '#ff0000'; // Red
      default:
        return '#000000'; // Black
    }
  }, []);

  // Create custom marker icons
  const createMarkerIcon = React.useCallback((color) => {
    return {
      path: 'M12 2C8.13 2 5 5.13 5 9c0 5.25 7 13 7 13s7-7.75 7-13c0-3.87-3.13-7-7-7zm0 9.5c-1.38 0-2.5-1.12-2.5-2.5s1.12-2.5 2.5-2.5 2.5 1.12 2.5 2.5-1.12 2.5-2.5 2.5z',
      fillColor: color,
      fillOpacity: 1,
      strokeColor: '#000000',
      strokeWeight: 1,
      scale: 2
    };
  }, []);

  // State to manage which marker is open and tower data
  const [selectedTower, setSelectedTower] = React.useState(null);
  const [towers, setTowers] = React.useState([]);
  const [loading, setLoading] = React.useState(true);

  // Fetch tower data from backend API
  React.useEffect(() => {
    const fetchTowers = async () => {
      try {
        const response = await fetch('http://localhost:5000/api/towers');
        if (!response.ok) {
          throw new Error(`HTTP error! status: ${response.status}`);
        }
        const data = await response.json();
        setTowers(data);
        setLoading(false);
      } catch (error) {
        console.error('Error fetching towers:', error);
        setLoading(false);
      }
    };

    fetchTowers();
  }, []);

  // Function to update tower status
  const updateTowerStatus = async (towerId, status, disfunctionality) => {
    try {
      const response = await fetch(`http://localhost:5000/api/towers/${towerId}`, {
        method: 'PUT',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({ status, disfunctionality })
      });
      
      if (response.ok) {
        const updatedTower = await response.json();
        // Update the local state
        setTowers(prevTowers => 
          prevTowers.map(tower => 
            tower.id === updatedTower.id ? updatedTower : tower
          )
        );
      } else {
        throw new Error(`Failed to update tower: ${response.status}`);
      }
    } catch (error) {
      console.error('Error updating tower status:', error);
    }
  };

  // If there's a map loading error
  if (loadError) {
    return <div>Error loading Google Maps: {loadError.message}</div>;
  }

  if (loading) {
    return <div>Loading...</div>;
  }

  // For debugging purposes - let's log the towers to see if we're getting data
  console.log('Towers data:', towers);

  return (
    <div className="App">
      <header className="App-header">
        <h1>Cellular Tower Status Map</h1>
      </header>
      {isLoaded ? (
        <GoogleMap
          mapContainerStyle={containerStyle}
          center={center}
          zoom={10}
          onLoad={onLoad}
          onUnmount={onUnmount}
        >
          {towers.map(tower => (
            <Marker
              key={tower.id}
              position={{ lat: tower.latitude, lng: tower.longitude }}
              icon={createMarkerIcon(getMarkerColor(tower.status))}
              title={`${tower.name} - ${tower.status}`}
              onClick={() => setSelectedTower(tower)}
            >
              {selectedTower?.id === tower.id && (
                <InfoWindow
                  onCloseClick={() => setSelectedTower(null)}
                >
                  <div>
                    <h3>{tower.name}</h3>
                    <p>Status: {tower.status}</p>
                    {tower.disfunctionality !== 'None' && (
                      <p><strong>Problem:</strong> {tower.disfunctionality}</p>
                    )}
                    <button onClick={() => updateTowerStatus(tower.id, 'operational', 'None')}>
                      Mark as Operational
                    </button>
                    <button onClick={() => updateTowerStatus(tower.id, 'warning', 'Signal degradation detected')}>
                      Set Warning
                    </button>
                    <button onClick={() => updateTowerStatus(tower.id, 'offline', 'Maintenance required')}>
                      Set Offline
                    </button>
                  </div>
                </InfoWindow>
              )}
            </Marker>
          ))}
        </GoogleMap>
      ) : (
        <div>Loading Google Maps...</div>
      )}
    </div>
  );
}

export default App;
