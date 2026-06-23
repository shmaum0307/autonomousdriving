import unittest
from pathlib import Path
import sys


sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from autodrive.config import Config
from autodrive.hardware import LidarSectors
from autodrive.planner import MissionPlanner, make_snapshot
from autodrive.vision import CrosswalkObservation, LaneObservation, TrafficLightObservation


class PlannerTests(unittest.TestCase):
    def setUp(self):
        self.config = Config()

    def test_lane_follow_steers_right_when_lane_center_is_right(self):
        planner = MissionPlanner(self.config, mode="time_trial")
        snapshot = make_snapshot(
            lane=LaneObservation(steering=0.5, confidence=0.9),
            timestamp_s=10.0,
        )
        output = planner.decide(snapshot)
        self.assertGreater(output.command.steer, 0)
        self.assertGreater(output.command.right, output.command.left)

    def test_lane_loss_stops_after_timeout(self):
        planner = MissionPlanner(self.config, mode="time_trial")
        planner.decide(
            make_snapshot(
                lane=LaneObservation(steering=0.1, confidence=0.9),
                timestamp_s=1.0,
            )
        )
        output = planner.decide(
            make_snapshot(
                lane=LaneObservation(steering=0.0, confidence=0.0),
                timestamp_s=1.0 + self.config.drive.no_lane_stop_after_s + 0.2,
            )
        )
        self.assertEqual(output.command.left, 0)
        self.assertEqual(output.command.right, 0)

    def test_obstacle_close_stops(self):
        planner = MissionPlanner(self.config, mode="obstacle")
        output = planner.decide(
            make_snapshot(
                lane=LaneObservation(steering=0.0, confidence=0.9),
                lidar=LidarSectors(front_mm=self.config.lidar.stop_distance_mm - 10),
                timestamp_s=5.0,
            )
        )
        self.assertEqual(output.phase, "obstacle")
        self.assertEqual(output.command.left, 0)
        self.assertEqual(output.command.right, 0)

    def test_red_light_stops_after_confirmation(self):
        planner = MissionPlanner(self.config, mode="traffic_light")
        red = TrafficLightObservation(state="red", confidence=0.8)
        planner.decide(make_snapshot(light=red, timestamp_s=1.0))
        output = planner.decide(make_snapshot(light=red, timestamp_s=1.1))
        self.assertEqual(output.phase, "traffic_light")
        self.assertEqual(output.command.left, 0)
        self.assertEqual(output.command.right, 0)

    def test_green_releases_after_red_stop(self):
        planner = MissionPlanner(self.config, mode="traffic_light")
        red = TrafficLightObservation(state="red", confidence=0.8)
        green = TrafficLightObservation(state="green", confidence=0.8)
        planner.decide(make_snapshot(light=red, timestamp_s=1.0))
        planner.decide(make_snapshot(light=red, timestamp_s=1.1))
        planner.decide(make_snapshot(light=green, timestamp_s=1.2))
        planner.decide(make_snapshot(light=green, timestamp_s=1.3))
        output = planner.decide(
            make_snapshot(
                lane=LaneObservation(steering=0.0, confidence=0.9),
                light=green,
                timestamp_s=1.5,
            )
        )
        self.assertEqual(output.reason, "lane follow")
        self.assertGreater(output.command.left, 0)

    def test_crosswalk_without_green_stops(self):
        planner = MissionPlanner(self.config, mode="traffic_light")
        output = planner.decide(
            make_snapshot(
                crosswalk=CrosswalkObservation(detected=True, confidence=1.0, stripe_count=4),
                timestamp_s=2.0,
            )
        )
        self.assertEqual(output.phase, "traffic_light")
        self.assertEqual(output.command.left, 0)

    def test_parking_sequence_finishes(self):
        planner = MissionPlanner(self.config, mode="parking", parking_slot=1)
        start = 100.0
        first = planner.decide(make_snapshot(timestamp_s=start))
        self.assertIn("parking", first.phase)
        total = sum(step.duration_s for step in self.config.parking.steps)
        done = planner.decide(make_snapshot(timestamp_s=start + total + 0.1))
        self.assertTrue(done.done)
        self.assertEqual(done.command.left, 0)
        self.assertEqual(done.command.right, 0)

    def test_parking_slot_two_mirrors_steering(self):
        planner_one = MissionPlanner(self.config, mode="parking", parking_slot=1)
        planner_two = MissionPlanner(self.config, mode="parking", parking_slot=2)
        t = 100.0 + self.config.parking.steps[0].duration_s + 0.01
        one = planner_one.decide(make_snapshot(timestamp_s=100.0))
        two = planner_two.decide(make_snapshot(timestamp_s=100.0))
        self.assertEqual(one.command.steer, two.command.steer)
        one = planner_one.decide(make_snapshot(timestamp_s=t))
        two = planner_two.decide(make_snapshot(timestamp_s=t))
        self.assertEqual(one.command.steer, -two.command.steer)


if __name__ == "__main__":
    unittest.main()
