# Warehouse release catalogue

Checked on 2 December 2026 Malaysia time. Use **gold** for approved reporting, **predictions** for published model and planning outputs, **analytics_ml** for research, **silver** for cleaned records and **bronze** for fixed source snapshots. **quality** and **audit** hold validation and run evidence.

Checked release: **20261201220025e72b29**. All 16 independent KPI reconciliations passed. The dependency inventory found 118 release datasets, with 102 retained and 16 for review. Review candidates have the BigQuery label `cp2_cleanup=review`. The label records the latest dependency scan and requires a retention decision. For a fresh scan, run the [release inventory script](../scripts/inventory_reporting_releases.py).

| Release dataset | Status | Evidence |
| --- | --- | --- |
| cp2r_20261014045314a561c6_gold | Retain | Dependency of retained release, Saved rollback history |
| cp2r_20261014045314a561c6_silver | Retain | Dependency of retained release, Saved rollback history |
| cp2r_20261014220032ad32f0_gold | Retain | Dependency of retained release, Saved rollback history |
| cp2r_20261014220032ad32f0_silver | Retain | Dependency of retained release, Saved rollback history |
| cp2r_202610152200214c6271_gold | Retain | Dependency of retained release, Saved rollback history |
| cp2r_202610152200214c6271_silver | Retain | Dependency of retained release, Saved rollback history |
| cp2r_20261016220027774e52_gold | Retain | Dependency of retained release, Saved rollback history |
| cp2r_20261016220027774e52_silver | Retain | Dependency of retained release, Saved rollback history |
| cp2r_20261017040441503488_gold | Review | No reference found in this scan |
| cp2r_20261017040441503488_silver | Review | No reference found in this scan |
| cp2r_20261017041003b1d038_gold | Retain | Dependency of retained release, Saved rollback history |
| cp2r_20261017041003b1d038_silver | Retain | Dependency of retained release, Saved rollback history |
| cp2r_202610172200425494d1_gold | Retain | Dependency of retained release, Saved rollback history |
| cp2r_202610172200425494d1_silver | Retain | Dependency of retained release, Saved rollback history |
| cp2r_20261018220032abbeee_gold | Retain | Dependency of retained release, Saved rollback history |
| cp2r_20261018220032abbeee_silver | Retain | Dependency of retained release, Saved rollback history |
| cp2r_202610211016248abea7_gold | Retain | Dependency of retained release, Saved rollback history |
| cp2r_202610211016248abea7_silver | Retain | Dependency of retained release, Saved rollback history |
| cp2r_20261021220103324a3c_gold | Retain | Dependency of retained release, Saved rollback history |
| cp2r_20261021220103324a3c_silver | Retain | Dependency of retained release, Saved rollback history |
| cp2r_20261022220029d2aeab_gold | Retain | Dependency of retained release, Saved rollback history |
| cp2r_20261022220029d2aeab_silver | Retain | Dependency of retained release, Saved rollback history |
| cp2r_20261023220021a1c3c8_gold | Retain | Dependency of retained release, Saved rollback history |
| cp2r_20261023220021a1c3c8_silver | Retain | Dependency of retained release, Saved rollback history |
| cp2r_202610242200193a8d5f_gold | Retain | Dependency of retained release, Saved rollback history |
| cp2r_202610242200193a8d5f_silver | Retain | Dependency of retained release, Saved rollback history |
| cp2r_202610252200573cf28c_gold | Retain | Dependency of retained release, Saved rollback history |
| cp2r_202610252200573cf28c_silver | Retain | Dependency of retained release, Saved rollback history |
| cp2r_202610262200166df274_gold | Review | No reference found in this scan |
| cp2r_202610262200166df274_silver | Review | No reference found in this scan |
| cp2r_20261027220023217d5b_gold | Retain | Dependency of retained release, Saved rollback history |
| cp2r_20261027220023217d5b_silver | Retain | Dependency of retained release, Saved rollback history |
| cp2r_202610282200353f444b_gold | Review | No reference found in this scan |
| cp2r_202610282200353f444b_silver | Review | No reference found in this scan |
| cp2r_20261029220025a8e51a_gold | Review | No reference found in this scan |
| cp2r_20261029220025a8e51a_silver | Review | No reference found in this scan |
| cp2r_20261030220043349b9a_gold | Review | No reference found in this scan |
| cp2r_20261030220043349b9a_silver | Review | No reference found in this scan |
| cp2r_20261031220026712b3e_gold | Review | No reference found in this scan |
| cp2r_20261031220026712b3e_silver | Review | No reference found in this scan |
| cp2r_20261101220023c8bb88_gold | Review | No reference found in this scan |
| cp2r_20261101220023c8bb88_silver | Review | No reference found in this scan |
| cp2r_2026110403202617fd34_gold | Retain | Dependency of retained release, Saved rollback history |
| cp2r_2026110403202617fd34_silver | Retain | Dependency of retained release, Saved rollback history |
| cp2r_2026110403310550a46b_gold | Retain | Dependency of retained release, Saved rollback history |
| cp2r_2026110403310550a46b_silver | Retain | Dependency of retained release, Saved rollback history |
| cp2r_20261104124621f10e26_gold | Retain | Dependency of retained release, Saved rollback history |
| cp2r_20261104124621f10e26_silver | Retain | Dependency of retained release, Saved rollback history |
| cp2r_202611042200385083a6_gold | Retain | Dependency of retained release, Saved rollback history |
| cp2r_202611042200385083a6_silver | Retain | Dependency of retained release, Saved rollback history |
| cp2r_202611051431547b513c_gold | Retain | Dependency of retained release, Saved rollback history |
| cp2r_202611051431547b513c_silver | Retain | Dependency of retained release, Saved rollback history |
| cp2r_2026110522003539ccac_gold | Retain | Dependency of retained release, Local reference, Saved rollback history |
| cp2r_2026110522003539ccac_silver | Retain | Dependency of retained release, Local reference, Saved rollback history |
| cp2r_202611062200507502dd_gold | Retain | Dependency of retained release, Saved rollback history |
| cp2r_202611062200507502dd_silver | Retain | Dependency of retained release, Saved rollback history |
| cp2r_2026110722003367d12d_gold | Retain | Dependency of retained release, Saved rollback history |
| cp2r_2026110722003367d12d_silver | Retain | Dependency of retained release, Saved rollback history |
| cp2r_202611082200320f8b54_gold | Retain | Dependency of retained release, Saved rollback history |
| cp2r_202611082200320f8b54_silver | Retain | Dependency of retained release, Saved rollback history |
| cp2r_20261109220023b511bb_gold | Retain | Dependency of retained release, Saved rollback history |
| cp2r_20261109220023b511bb_silver | Retain | Dependency of retained release, Saved rollback history |
| cp2r_20261110220026726b58_gold | Retain | Dependency of retained release, Saved rollback history |
| cp2r_20261110220026726b58_silver | Retain | Dependency of retained release, Saved rollback history |
| cp2r_20261111220025f8bd31_gold | Retain | Dependency of retained release, Saved rollback history |
| cp2r_20261111220025f8bd31_silver | Retain | Dependency of retained release, Saved rollback history |
| cp2r_20261112220024dced19_gold | Retain | Dependency of retained release, Saved rollback history |
| cp2r_20261112220024dced19_silver | Retain | Dependency of retained release, Saved rollback history |
| cp2r_2026111322001801cbb2_gold | Review | No reference found in this scan |
| cp2r_2026111322001801cbb2_silver | Review | No reference found in this scan |
| cp2r_202611140551175231db_gold | Retain | Current view, Dependency of retained release, Saved rollback history |
| cp2r_202611140551175231db_silver | Retain | Dependency of retained release, Saved rollback history |
| cp2r_20261114062136d9dc2f_gold | Retain | Dependency of retained release, Saved rollback history |
| cp2r_20261114062136d9dc2f_silver | Retain | Dependency of retained release, Saved rollback history |
| cp2r_202611142200211486c6_gold | Retain | Dependency of retained release, Saved rollback history |
| cp2r_202611142200211486c6_silver | Retain | Dependency of retained release, Saved rollback history |
| cp2r_202611151529442c26e8_gold | Retain | Dependency of retained release, Saved rollback history |
| cp2r_202611151529442c26e8_silver | Retain | Dependency of retained release, Saved rollback history |
| cp2r_202611152200309b7f4e_gold | Retain | Dependency of retained release, Saved rollback history |
| cp2r_202611152200309b7f4e_silver | Retain | Dependency of retained release, Saved rollback history |
| cp2r_202611160431487978e6_gold | Retain | Dependency of retained release, Saved rollback history |
| cp2r_202611160431487978e6_silver | Retain | Dependency of retained release, Saved rollback history |
| cp2r_202611162200233d19b4_gold | Retain | Dependency of retained release, Saved rollback history |
| cp2r_202611162200233d19b4_silver | Retain | Dependency of retained release, Saved rollback history |
| cp2r_20261117220027db4e28_gold | Retain | Dependency of retained release, Saved rollback history |
| cp2r_20261117220027db4e28_silver | Retain | Dependency of retained release, Saved rollback history |
| cp2r_20261118104700e5e1a3_gold | Retain | Dependency of retained release, Saved rollback history |
| cp2r_20261118104700e5e1a3_silver | Retain | Dependency of retained release, Saved rollback history |
| cp2r_202611182200262bf64f_gold | Retain | Dependency of retained release, Saved rollback history |
| cp2r_202611182200262bf64f_silver | Retain | Dependency of retained release, Saved rollback history |
| cp2r_202611192200215307da_gold | Retain | Dependency of retained release, Saved rollback history |
| cp2r_202611192200215307da_silver | Retain | Dependency of retained release, Saved rollback history |
| cp2r_2026112022003093316a_gold | Retain | Dependency of retained release, Saved rollback history |
| cp2r_2026112022003093316a_silver | Retain | Dependency of retained release, Saved rollback history |
| cp2r_2026112122003072f8da_gold | Retain | Dependency of retained release, Saved rollback history |
| cp2r_2026112122003072f8da_silver | Retain | Dependency of retained release, Saved rollback history |
| cp2r_202611222200227ec715_gold | Retain | Dependency of retained release, Saved rollback history |
| cp2r_202611222200227ec715_silver | Retain | Dependency of retained release, Saved rollback history |
| cp2r_20261123152740ed8983_gold | Retain | Dependency of retained release, Saved rollback history |
| cp2r_20261123152740ed8983_silver | Retain | Dependency of retained release, Saved rollback history |
| cp2r_2026112322004731816a_gold | Retain | Dependency of retained release, Saved rollback history |
| cp2r_2026112322004731816a_silver | Retain | Dependency of retained release, Saved rollback history |
| cp2r_2026112422004261fa18_gold | Retain | Dependency of retained release, Saved rollback history |
| cp2r_2026112422004261fa18_silver | Retain | Dependency of retained release, Saved rollback history |
| cp2r_202611252200495644f9_gold | Retain | Dependency of retained release, Saved rollback history |
| cp2r_202611252200495644f9_silver | Retain | Dependency of retained release, Saved rollback history |
| cp2r_20261126220028af07f3_gold | Retain | Dependency of retained release, Saved rollback history |
| cp2r_20261126220028af07f3_silver | Retain | Dependency of retained release, Saved rollback history |
| cp2r_20261127220016b4a78d_gold | Retain | Dependency of retained release, Saved rollback history |
| cp2r_20261127220016b4a78d_silver | Retain | Dependency of retained release, Saved rollback history |
| cp2r_2026112822003588492a_gold | Retain | Dependency of retained release, Saved rollback history |
| cp2r_2026112822003588492a_silver | Retain | Dependency of retained release, Saved rollback history |
| cp2r_20261129220035432e94_gold | Retain | Dependency of retained release, Saved rollback history |
| cp2r_20261129220035432e94_silver | Retain | Dependency of retained release, Saved rollback history |
| cp2r_202611302200491a5408_gold | Retain | Dependency of retained release, Saved rollback history |
| cp2r_202611302200491a5408_silver | Retain | Dependency of retained release, Saved rollback history |
| cp2r_20261201220025e72b29_gold | Retain | Current view, Dependency of retained release |
| cp2r_20261201220025e72b29_silver | Retain | Current view, Dependency of retained release |
