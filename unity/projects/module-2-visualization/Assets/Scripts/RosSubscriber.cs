using UnityEngine;
using Unity.Robotics.ROSTCPConnector;
using RosMessageTypes.Sensor;

public class RosSubscriber : MonoBehaviour
{
    void Start()
    {
        ROSConnection.GetOrCreateInstance().Subscribe<LaserScanMsg>("/scan", LaserScanCallback);
        ROSConnection.GetOrCreateInstance().Subscribe<ImageMsg>("/camera/depth/image_raw", ImageCallback);
    }

    void LaserScanCallback(LaserScanMsg msg)
    {
        // Process LiDAR data here
        Debug.Log("Received LaserScan message");
    }

    void ImageCallback(ImageMsg msg)
    {
        // Process depth camera data here
        Debug.Log("Received Image message");
    }
}
