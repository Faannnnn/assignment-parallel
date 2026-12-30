package dcrms.client;

import dcrms.common.AvailabilityResult;
import dcrms.common.Facility;
import dcrms.common.FacilityReservationService;
import dcrms.common.ReservationRecord;
import dcrms.common.ReservationRequest;
import dcrms.common.ReservationResponse;

import java.rmi.ConnectException;
import java.rmi.NotBoundException;
import java.rmi.RemoteException;
import java.rmi.UnknownHostException;
import java.rmi.registry.LocateRegistry;
import java.rmi.registry.Registry;
import java.util.List;
import java.util.Scanner;

/**
 * Remote client for the DCRMS Distributed Facility Reservation Application (Java RMI).
 * Supports:
 *   --host <host>        RMI registry host (default: 127.0.0.1)
 *   --port <port>        RMI registry port (default: 1099)
 *   --demo               Runs automated end-to-end showcase & error-handling scenarios
 *   --benchmark <count>  Runs latency benchmark over <count> remote invocations
 */
public class FacilityClient {

    public static void main(String[] args) {
        String host = "127.0.0.1";
        int port = 1099;
        boolean demoMode = false;
        int benchmarkRuns = 0;

        for (int i = 0; i < args.length; i++) {
            if ("--host".equals(args[i]) && i + 1 < args.length) {
                host = args[++i];
            } else if ("--port".equals(args[i]) && i + 1 < args.length) {
                port = Integer.parseInt(args[++i]);
            } else if ("--demo".equals(args[i])) {
                demoMode = true;
            } else if ("--benchmark".equals(args[i]) && i + 1 < args.length) {
                benchmarkRuns = Integer.parseInt(args[++i]);
            }
        }

        FacilityReservationService service = connectToService(host, port);
        if (service == null) {
            System.exit(2);
        }

        try {
            if (benchmarkRuns > 0) {
                runBenchmark(service, benchmarkRuns);
            } else if (demoMode) {
                runAutomatedDemo(service);
            } else {
                runInteractiveMenu(service);
            }
        } catch (RemoteException re) {
            handleRemoteException("during remote method invocation", re);
            System.exit(3);
        }
    }

    private static FacilityReservationService connectToService(String host, int port) {
        try {
            System.out.printf("[DOS-Client] Connecting to RMI Registry at %s:%d...%n", host, port);
            Registry registry = LocateRegistry.getRegistry(host, port);
            FacilityReservationService service =
                    (FacilityReservationService) registry.lookup(FacilityReservationService.SERVICE_NAME);
            String pong = service.ping();
            System.out.println("[DOS-Client] Connected successfully (" + pong + ")");
            return service;
        } catch (ConnectException ce) {
            System.err.println("[DOS-Client][ERROR] Server unavailable: Unable to reach RMI registry at "
                    + host + ":" + port + ". Please ensure FacilityServer is running.");
        } catch (UnknownHostException uhe) {
            System.err.println("[DOS-Client][ERROR] Unknown RMI host: " + host);
        } catch (NotBoundException nbe) {
            System.err.println("[DOS-Client][ERROR] Service '" + FacilityReservationService.SERVICE_NAME
                    + "' is not bound on the RMI registry.");
        } catch (RemoteException re) {
            handleRemoteException("while connecting to RMI registry", re);
        }
        return null;
    }

    private static void runAutomatedDemo(FacilityReservationService service) throws RemoteException {
        System.out.println("\n=== PART A (DOS / Java RMI) AUTOMATED DEMONSTRATION ===");

        System.out.println("\n1) Invoking listFacilities() [Receiving serialized List<Facility>]:");
        List<Facility> facilities = service.listFacilities();
        for (Facility f : facilities) {
            System.out.println("   - " + f);
        }

        System.out.println("\n2) Invoking checkAvailability('LAB-101', '2026-12-31', '14:00-16:00'):");
        AvailabilityResult avail1 = service.checkAvailability("LAB-101", "2026-12-31", "14:00-16:00");
        System.out.println("   -> " + avail1);

        System.out.println("\n3) Invoking submitReservation() [Sending serialized ReservationRequest]:");
        ReservationRequest req = new ReservationRequest(
                "LAB-101", "STU-2024-001", "Arfan Hakim",
                "2026-12-31", "14:00-16:00", "Parallel Systems Lab Testing"
        );
        ReservationResponse res1 = service.submitReservation(req);
        System.out.println("   -> " + res1);

        System.out.println("\n4) Testing double-booking conflict on same facility/date/slot:");
        ReservationRequest conflictReq = new ReservationRequest(
                "LAB-101", "STU-2024-002", "Nadia Lim",
                "2026-12-31", "14:00-16:00", "Group Project Demo"
        );
        ReservationResponse res2 = service.submitReservation(conflictReq);
        System.out.println("   -> " + res2);

        System.out.println("\n5) Testing invalid facility ID handling:");
        AvailabilityResult invalidAvail = service.checkAvailability("UNKNOWN-999", "2026-12-31", "10:00-12:00");
        System.out.println("   -> " + invalidAvail);

        System.out.println("\n6) Retrieving reservations for 'STU-2024-001':");
        List<ReservationRecord> records = service.getReservations("STU-2024-001");
        for (ReservationRecord rec : records) {
            System.out.println("   - " + rec);
        }

        if (res1.isSuccess() && res1.getRecord() != null) {
            System.out.println("\n7) Cancelling created demo reservation " + res1.getRecord().getReservationId() + ":");
            ReservationResponse cancelRes = service.cancelReservation(
                    res1.getRecord().getReservationId(), "STU-2024-001");
            System.out.println("   -> " + cancelRes);
        }

        System.out.println("\n=== PART A AUTOMATED DEMO COMPLETE ===");
    }

    private static void runBenchmark(FacilityReservationService service, int runs) throws RemoteException {
        // Warm-up calls so JVM JIT and RMI connection pool stabilize.
        for (int i = 0; i < 5; i++) {
            service.ping();
            service.listFacilities();
        }

        long[] pingLatenciesNs = new long[runs];
        long[] listLatenciesNs = new long[runs];
        long[] checkLatenciesNs = new long[runs];

        for (int i = 0; i < runs; i++) {
            long t0 = System.nanoTime();
            service.ping();
            pingLatenciesNs[i] = System.nanoTime() - t0;

            long t1 = System.nanoTime();
            service.listFacilities();
            listLatenciesNs[i] = System.nanoTime() - t1;

            long t2 = System.nanoTime();
            service.checkAvailability("LAB-101", "2026-12-31", "10:00-12:00");
            checkLatenciesNs[i] = System.nanoTime() - t2;
        }

        printStats("ping", pingLatenciesNs);
        printStats("listFacilities", listLatenciesNs);
        printStats("checkAvailability", checkLatenciesNs);
    }

    private static void printStats(String op, long[] samplesNs) {
        double sumMs = 0.0;
        double minMs = Double.MAX_VALUE;
        double maxMs = 0.0;
        for (long ns : samplesNs) {
            double ms = ns / 1_000_000.0;
            sumMs += ms;
            if (ms < minMs) minMs = ms;
            if (ms > maxMs) maxMs = ms;
        }
        double avgMs = sumMs / samplesNs.length;
        System.out.printf("BENCHMARK_RESULT op=%s runs=%d avg_ms=%.4f min_ms=%.4f max_ms=%.4f%n",
                op, samplesNs.length, avgMs, minMs, maxMs);
    }

    private static void runInteractiveMenu(FacilityReservationService service) throws RemoteException {
        Scanner scanner = new Scanner(System.in);
        while (true) {
            System.out.println("\n--- DCRMS Java RMI Client Menu ---");
            System.out.println("1. List all campus facilities");
            System.out.println("2. Check facility availability");
            System.out.println("3. Submit facility reservation");
            System.out.println("4. View reservations");
            System.out.println("5. Cancel reservation");
            System.out.println("0. Exit");
            System.out.print("Select option: ");

            String choice = scanner.nextLine().trim();
            switch (choice) {
                case "1":
                    for (Facility f : service.listFacilities()) {
                        System.out.println("  " + f);
                    }
                    break;
                case "2":
                    System.out.print("Facility ID (e.g., LAB-101): ");
                    String facId = scanner.nextLine();
                    System.out.print("Date (YYYY-MM-DD): ");
                    String date = scanner.nextLine();
                    System.out.print("Time Slot (e.g., 14:00-16:00): ");
                    String slot = scanner.nextLine();
                    System.out.println("  " + service.checkAvailability(facId, date, slot));
                    break;
                case "3":
                    System.out.print("Facility ID: ");
                    String rFacId = scanner.nextLine();
                    System.out.print("Requester ID (e.g., STU-101): ");
                    String reqId = scanner.nextLine();
                    System.out.print("Requester Name: ");
                    String reqName = scanner.nextLine();
                    System.out.print("Date (YYYY-MM-DD): ");
                    String rDate = scanner.nextLine();
                    System.out.print("Time Slot: ");
                    String rSlot = scanner.nextLine();
                    System.out.print("Purpose: ");
                    String purpose = scanner.nextLine();
                    ReservationResponse resp = service.submitReservation(
                            new ReservationRequest(rFacId, reqId, reqName, rDate, rSlot, purpose));
                    System.out.println("  " + resp);
                    break;
                case "4":
                    System.out.print("Requester ID (leave blank for all): ");
                    String filterId = scanner.nextLine();
                    List<ReservationRecord> list = service.getReservations(filterId);
                    if (list.isEmpty()) {
                        System.out.println("  No reservations found.");
                    } else {
                        for (ReservationRecord rec : list) {
                            System.out.println("  " + rec);
                        }
                    }
                    break;
                case "5":
                    System.out.print("Reservation ID (e.g., RES-1001): ");
                    String cancelId = scanner.nextLine();
                    System.out.print("Requester ID: ");
                    String ownerId = scanner.nextLine();
                    System.out.println("  " + service.cancelReservation(cancelId, ownerId));
                    break;
                case "0":
                    System.out.println("[DOS-Client] Goodbye.");
                    return;
                default:
                    System.out.println("Invalid option. Please choose 0-5.");
            }
        }
    }

    private static void handleRemoteException(String context, RemoteException re) {
        System.err.println("[DOS-Client][ERROR] Remote communication failed " + context + ": " + re.getMessage());
        if (re.getCause() != null) {
            System.err.println("  Root cause: " + re.getCause().getClass().getSimpleName()
                    + " - " + re.getCause().getMessage());
        }
        System.err.println("  Action: Verify FacilityServer is running and reachable on the network.");
    }
}
